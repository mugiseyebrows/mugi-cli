import argparse
import sys
from .shared import eprint, glob_paths_files
import random
import re
from functools import cmp_to_key
from bashrange import expand_args

NUM_RX = r'([-+]?(\d+(\.\d*)?|\.\d+)([eE][-+]?\d+)?)'

def num_value(s):
    m = re.search(NUM_RX, s)
    if m:
        return float(m.group(1))

def cmp_numeric(s1, s2):
    if s1 == s2:
        return 0
    v1 = num_value(s1)
    v2 = num_value(s2)

    #print(v1, v2)

    if v1 is None and v2 is None:
        return -1 if s1 < s2 else 1
    if v1 is None:
        return -1
    if v2 is None:
        return 1
    if v1 == v2:
        return -1 if s1 < s2 else 1
    return -1 if v1 < v2 else 1
    
# todo: 
# strip \r
# -z (null line delimiter)
# in place multiple files
# int sort, float sort, ip sort

def main():
    parser = argparse.ArgumentParser(description='sorts lines')
    parser.add_argument('--numeric-sort', '-n', action='store_true')
    parser.add_argument('--reverse', '-r', action='store_true')
    parser.add_argument('--random-sort', '-R', action='store_true')
    parser.add_argument('--unique', '-u', action='store_true')
    parser.add_argument('--in-place','-i', action='store_true')
    parser.add_argument('path', nargs="*")

    args = parser.parse_args(expand_args())
    paths = glob_paths_files(args.path)

    if len(paths) != 1 and args.in_place:
        raise ValueError('--in-place not implemented for more than one file')

    lines = []
    for path in paths:
        with open(path, encoding='utf-8') as f:
            lines.extend(f.readlines())

    lines = [line.rstrip('\n') for line in lines]
    
    if args.random_sort:
        lines = [(line, random.random()) for line in lines]
        lines.sort(key=lambda item: item[1])
        lines = [e[0] for e in lines]
    elif args.numeric_sort:
        lines.sort(key=cmp_to_key(cmp_numeric))
    else:
        lines.sort()

    if args.unique:
        for line in lines:
            if line not in res:
                res.append(line)
        lines = res

    if args.reverse:
        it = reversed(lines)
    else:
        it = iter(lines)

    if args.in_place:
        with open(paths[0], 'w', encoding='utf-8') as f:
            for line in it:
                print(line, file=f)
    else:
        for line in it:
            sys.stdout.buffer.write((line + "\n").encode('utf-8'))

if __name__ == "__main__":
    main()