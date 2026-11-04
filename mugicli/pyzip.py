from zipfile import ZipFile, ZIP_LZMA
import sys
import os
from .shared import has_magic
from fnmatch import fnmatch

def usage(ret):
    print("usage: pyzip path\\to\\zip_file.zip [glob1] [glob2] source1 [source2] [source3]")
    print()
    print("examples: ")
    print("  pyzip project-0.0.1.zip *.cpp *.h Makefile* *.pro D:\\dev\\project")
    print("  pyzip docs.zip D:\\dev\\docs")
    sys.exit(ret)

def main():
    args = sys.argv[1:]

    if '-h' in args or '--help' in args:
        return usage(0)
    if len(args) < 2:
        print(args)
        return usage(1)

    zipPath = args[0]
    if os.path.splitext(zipPath)[1] != '.zip':
        return usage(1)

    globs = []
    paths = []

    # todo [-b name] [--base name] [-p 1]

    i = 1
    while i < len(args):
        arg = args[i]
        if has_magic(arg):
            globs.append(arg)
        else:
            if os.path.exists(arg):
                paths.append(arg)
            else:
                raise ValueError("{} does not exist".format(arg))
        i += 1

    print("globs", globs, "paths", paths)

    if len(globs) == 0:
        globs.append('*')

    if len(paths) == 0:
        return usage(1)

    with ZipFile(zipPath, "w", compression=ZIP_LZMA) as zip:
        for source in paths:
            base = os.path.dirname(source)
            if os.path.isfile(source):
                zip.write(source, os.path.basename(source))
            else:
                for root, dirs, files in os.walk(source):                    
                    for name in files:
                        m = False
                        for glob in globs:
                            if fnmatch(name, glob):
                                m = True
                                break
                        if not m:
                            continue
                        p = os.path.join(root, name)
                        relpath = os.path.relpath(p, base)
                        zip.write(p, relpath)
                        print("write", p, relpath)

if __name__ == "__main__":
    main()