import argparse
import os
from . import include_exclude
from bashrange import expand_args
from shortwalk import walk
from treelib import Tree

def all_files(path, maxdepth):
    tree = Tree()
    tree.create_node(os.path.basename(path), path)
    for root, dirs, files in walk(path, maxdepth=maxdepth):
        for name in files:
            tree.create_node(name, identifier=os.path.join(root, name), parent=root)
        for name in dirs:
            tree.create_node(name, identifier=os.path.join(root, name), parent=root)
    return tree

def selected_files(path, maxdepth, include, exclude):

    files1 = set()
    
    for root, dirs, files in walk(path, maxdepth=maxdepth):
        for name in files:
            if include_exclude(include, exclude, name):
                files1.add(os.path.join(root, name))
        for name in list(dirs):
            if not include_exclude(None, exclude, name):
                dirs.remove(name)

    tree = Tree()

    tree.create_node(os.path.basename(path), identifier=path)

    def create_dirs(filepath):
        root = os.path.dirname(filepath)
        if tree.contains(root):
            return
        create_dirs(root)
        parent=os.path.dirname(root)
        tree.create_node(os.path.basename(root), identifier=root, parent=parent)

    for path1 in files1:
        root = os.path.dirname(path1)
        basename = os.path.basename(path1)
        create_dirs(path1)
        tree.create_node(basename, identifier=path1, parent=root)
    
    return tree

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--maxdepth', type=int, default=0)
    parser.add_argument('-i', '--include', nargs='+', help='include files globs')
    parser.add_argument('-e', '--exclude', nargs='+', help='include files globs')
    parser.add_argument('path')

    args = parser.parse_args(expand_args())

    #print(args); exit(0)
    include = args.include
    exclude = args.exclude
    path = os.path.realpath(args.path)
    maxdepth = args.maxdepth

    if not os.path.isdir(path):
        raise ValueError("not a dir {}".format(path))

    if include is None and exclude is None:
        tree = all_files(path, maxdepth)
    else:
        tree = selected_files(path, maxdepth, include, exclude)
    text = tree.show(stdout = False)
    print(text)

if __name__ == "__main__":
    main()