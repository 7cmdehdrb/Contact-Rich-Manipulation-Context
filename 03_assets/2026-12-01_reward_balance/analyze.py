"""Read supplied event files without changing training logs or loading policy code."""
from pathlib import Path
from collections import defaultdict
import hashlib
import json
import math
import statistics
import struct

import yaml
from tensorboard.compat.proto.event_pb2 import Event

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / 'logs/TEMP/2026-12-01'


class ConfigLoader(yaml.SafeLoader):
    pass


def unknown(loader, tag, node):
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    if isinstance(node, yaml.MappingNode):
        return loader.construct_mapping(node)
    return loader.construct_scalar(node)


ConfigLoader.add_multi_constructor('tag:yaml.org,2002:python/', unknown)


def events(path):
    with path.open('rb') as handle:
        while header := handle.read(12):
            if len(header) != 12:
                raise ValueError('Truncated record header')
            size = struct.unpack('<Q', header[:8])[0]
            payload = handle.read(size)
            crc = handle.read(4)
            if len(payload) != size or len(crc) != 4:
                raise ValueError('Truncated event record')
            yield Event.FromString(payload)


def main():
    result = []
    for env in sorted(SOURCE.iterdir()):
        candidates = list(env.glob('*/model_*.pt'))
        checkpoint = max(candidates, key=lambda p: (p.parent.name, int(p.stem.split('_')[-1])))
        run = checkpoint.parent
        cutoff = int(checkpoint.stem.split('_')[-1])
        cfg = yaml.load((run / 'params/env.yaml').read_text(encoding='utf-8'), Loader=ConfigLoader)
        terms = {k: v for k, v in cfg['rewards'].items() if isinstance(v, dict) and v.get('weight', 0) != 0}
        records = defaultdict(dict)
        event_paths = sorted(run.glob('events*'))
        duplicates = 0
        for path in event_paths:
            for event in events(path):
                for value in event.summary.value:
                    if value.HasField('simple_value'):
                        if event.step in records[value.tag]:
                            duplicates += 1
                        records[value.tag][event.step] = float(value.simple_value)
        reward_tags = ['Episode_Reward/' + k for k in terms]
        assert all(t in records for t in reward_tags)
        common = set.intersection(*(set(records[t]) for t in reward_tags))
        assert cutoff in common
        windows = {}
        for size in [1, 100, 500]:
            steps = list(range(cutoff - size + 1, cutoff + 1))
            assert all(s in common for s in steps)
            averages = {k: statistics.fmean(records['Episode_Reward/' + k][s] for s in steps) for k in terms}
            assert all(math.isfinite(v) for v in averages.values())
            positive = sum(v for v in averages.values() if v > 0)
            penalty = -sum(v for v in averages.values() if v < 0)
            rows = {k: {'value': v, 'weight': terms[k]['weight'],
                        'within_sign_pct': 100 * abs(v) / (positive if v >= 0 else penalty),
                        'absolute_pct': 100 * abs(v) / (positive + penalty)} for k, v in averages.items()}
            train = {t: statistics.fmean(records[t][s] for s in steps if s in records[t])
                     for t in ['Train/mean_reward', 'Train/mean_episode_length', 'Metrics/timeout_success_rate']}
            windows[str(size)] = dict(start=steps[0], end=steps[-1], n=len(steps),
                                     positive=positive, penalty=penalty, net=positive - penalty,
                                     penalty_to_positive_pct=100 * penalty / positive,
                                     positive_absolute_pct=100 * positive / (positive + penalty),
                                     terms=rows, context=train)
        result.append(dict(environment=env.name, run=str(run.relative_to(ROOT)),
                           checkpoint=str(checkpoint.relative_to(ROOT)), checkpoint_step=cutoff,
                           event_files=[dict(path=str(p.relative_to(ROOT)), sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in event_paths],
                           log_max_step=max(common), duplicate_scalars=duplicates,
                           episode_length_s=cfg['episode_length_s'],
                           reward_config=terms,
                           obstacle_settings={k: v for k, v in cfg.items() if k.startswith('obstacle_') and not isinstance(v, dict)},
                           windows=windows))
    destination = Path(__file__).with_name('results.json')
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    for env in result:
        print(env['environment'], 'checkpoint', env['checkpoint_step'], 'last_log', env['log_max_step'])
        for size, w in env['windows'].items():
            print('window', size, 'positive', w['positive'], 'penalty', w['penalty'], 'net', w['net'], 'penalty/positive%', w['penalty_to_positive_pct'])
        for name, row in env['windows']['100']['terms'].items():
            print(name, 'value', round(row['value'], 7), 'within_sign%', round(row['within_sign_pct'], 3), 'weight', row['weight'])


if __name__ == '__main__':
    main()
