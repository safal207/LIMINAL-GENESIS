"""Reproducible, offline comparison of frozen learned vs untrained policies."""
from dataclasses import asdict, replace
import json
from pathlib import Path
from .cell import Cell, State, Environment, Memory, Channel

LIGHT = Environment('light', 5, 1)
DARK = Environment('dark', 1, 5)


def run(state, schedule, *, learning):
    records = []
    for env in schedule:
        transition = Cell.step(state, env, learning=learning)
        records.append(transition)
        state = transition.after
    return state, records


def evaluate(state, schedule):
    final, records = run(state, schedule, learning=False)
    optimal = sum(t.action is not None and t.offered == max(e.a, e.b)
                  for t, e in zip(records, schedule))
    return {
        'steps': len(schedule), 'optimal_actions': optimal,
        'accuracy': optimal / len(schedule), 'final_energy': final.energy,
        'survived': final.alive, 'active_steps': sum(t.action is not None for t in records),
        'energy_ledger_valid': all(t.balanced for t in records),
        'memory_unchanged': (state.light, state.dark) == (final.light, final.dark),
    }


def experiment():
    trained, _ = run(State(), [LIGHT, DARK] * 12, learning=True)
    # Reset resource and time to match baseline; transfer only learned memory.
    frozen = replace(State(), light=trained.light, dark=trained.dark)
    # Different temporal sequence than training, same contextual payoff rule.
    balanced = [DARK, DARK, LIGHT, LIGHT] * 25
    challenge = [DARK, DARK, DARK, LIGHT] * 25
    learned = evaluate(frozen, balanced)
    baseline = evaluate(State(), balanced)
    stress = evaluate(frozen, challenge)
    stress_baseline = evaluate(State(), challenge)
    # Round-trip serialization, no trainer or external service required.
    restored = restore(json.loads(json.dumps(asdict(frozen))))
    replay = evaluate(restored, balanced)
    criteria = {
        'learned_accuracy_at_least_90_pct': learned['accuracy'] >= .9,
        'gain_at_least_30_percentage_points': learned['accuracy'] - baseline['accuracy'] >= .3,
        'survives_100_steps_in_both_schedules': learned['survived'] and stress['survived'],
        'memory_frozen': learned['memory_unchanged'] and stress['memory_unchanged'],
        'energy_conserved': all(r['energy_ledger_valid'] for r in (learned, baseline, stress, stress_baseline)),
        'checkpoint_replay_identical': replay == learned,
    }
    return {'training_steps': 24, 'balanced': {'learned': learned, 'baseline': baseline},
            'challenge': {'learned': stress, 'baseline': stress_baseline}, 'criteria': criteria,
            'passed': all(criteria.values())}


def restore(data):
    return State(energy=data['energy'], tick=data['tick'],
                 light=Memory(**data['light']), dark=Memory(**data['dark']))


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = experiment()
    content = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        args.output.write_text(content + '\n', encoding='utf-8')
    print(content)
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
