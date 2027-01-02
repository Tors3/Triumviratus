"""Chess960: incremental accumulators against the refresh (nnperft) and the same tree across engines.
python chess960_eval.py <network folder> <engine...>   The first position is the one of the king that castles without moving."""
import concurrent.futures as cf
import re
import subprocess
import sys

F = """bqnb1rkr/pp3ppp/3ppn2/2p5/5P2/P2P4/NPP1P1PP/BQ1BNRKR w HFhf - 0 9
2nnrbkr/p1qppppp/8/1ppb4/6PP/3PP3/PPP2P2/BQNNRBKR w HEhe - 1 9
b1q1rrkb/pppppppp/3nn3/8/P7/1PPP4/4PPPP/BQNNRKRB w GE - 1 9
qbbnnrkr/2pp2pp/p7/1p2pp2/8/P3PP2/1PPP1KPP/QBBNNR1R w hf - 0 9
4rkr1/pppppppp/8/8/8/8/PPPPPPPP/4RKR1 w GEge - 0 1
1r3kr1/pppppppp/2bnnb2/8/8/2BNNB2/PPPPPPPP/1R3KR1 w GBgb - 0 1
rk5r/pppppppp/1bnqnb2/8/8/1BNQNB2/PPPPPPPP/RK5R w HAha - 0 1
2rkr3/pppppppp/1bnqnb2/8/8/1BNQNB2/PPPPPPPP/2RKR3 w ECec - 0 1
5krr/pppppppp/1bnqnb2/8/8/1BNQNB2/PPPPPPPP/5KRR w Gg - 0 1
rrk5/pppppppp/1bnqnb2/8/8/1BNQNB2/PPPPPPPP/RRK5 w Bb - 0 1""".split('\n')


def run(e):
    p = subprocess.Popen([e], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=sys.argv[1])

    def w(c):
        p.stdin.write(c + '\n')
        p.stdin.flush()
    w('setoption name UCI_Chess960 value true')
    tree = []
    for f in F:
        w('ucinewgame')
        w('position fen ' + f)
        w('go depth 13')
        k = None
        for o in p.stdout:
            m = re.search(r'score (\w+ -?\d+).* nodes (\d+)', o)
            if o.startswith('info depth') and m:
                k = m.groups()
            if o.startswith('bestmove'):
                tree.append((k, o.split()[1]))
                break
    for f in F:
        w('position fen ' + f)
        w('nnperft 3')
    w('quit')
    t = p.stdout.read()
    return e, tree, [int(x) for x in re.findall(r'verified (\d+)', t)], [int(x) for x in re.findall(r'bad (\d+)', t)]


with cf.ThreadPoolExecutor(3) as ex:
    R = list(ex.map(run, sys.argv[2:]))
for e, t, v, b in R:
    print(f'{e[-45:]:46s} tree {"= first" if t == R[0][1] else "DIFFERENT"}  verified {sum(v)}  wrong {b if any(b) else 0}')
sys.exit(any(t != R[0][1] or any(b) for _, t, _, b in R))
