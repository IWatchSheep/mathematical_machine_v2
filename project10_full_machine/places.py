"""Which files and folders the full machine may read and write. D77-05, D68-01, ED-70-6.

Built on the accepted path rules of ``machine_runner.paths``. A folder is used
only when it is an ordinary folder under its one exact name: no link, junction,
or other reparse point in it or above it, and no second spelling of it. Its
identity is kept and compared again before every write.

Limit: between a comparison and the write that follows it, another process of
the same user could still exchange a folder. Files are created exclusively, so
nothing existing is ever replaced, but this is no protection from a hostile
program that runs at the same time.
"""

import hashlib
import json
import os
import re
import sys
from pathlib import Path

from machine_runner.paths import (
    DIRECTORY, ORDINARY, UNKNOWN, create_exclusive, file_identity, inspect_path, inside_root,
    join_relative, lexical_absolute, lexical_relative, parent_path, read_ordinary, same_identity, walk_ancestors,
)

from project10_full_machine.registry import ConfigurationFault

READ_LIMIT = 1048576
PROGRAM_FILE_LIMIT = 268435456
SHA256 = re.compile("[0-9a-f]{64}")


def exact(text):
    """The path with forward slashes, or ConfigurationFault."""

    path = text.replace("\\", "/") if os.name == "nt" else text
    if lexical_absolute(path) is None:
        raise ConfigurationFault("not an exact absolute path: " + text)
    return path


def chain(path):
    """The identity of a folder and of every folder above it."""

    found = []
    while path is not None:
        found.append(file_identity(path))
        above = parent_path(path)
        if above == path:
            break
        path = above
    return tuple(found)


class Folder:
    """An ordinary folder that was judged once and is compared before each write."""

    def __init__(self, path):
        self.path = exact(path)
        if walk_ancestors(self.path) is not None or not os.path.lexists(self.path) or inspect_path(self.path) != DIRECTORY:
            raise ConfigurationFault("not an ordinary folder without links: " + self.path)
        try:
            real = os.path.realpath(self.path, strict=True).replace("\\", "/")
        except OSError as fault:
            raise ConfigurationFault("the folder cannot be judged: " + self.path) from fault
        if not same_identity(real, self.path):
            raise ConfigurationFault("another spelling of a folder: " + self.path)
        self.identities = chain(self.path)
        if None in self.identities or UNKNOWN in self.identities:
            raise ConfigurationFault("the folder cannot be judged: " + self.path)

    def check(self):
        if walk_ancestors(self.path) is not None or chain(self.path) != self.identities:
            raise ConfigurationFault("the folder was exchanged: " + self.path)

    def names(self):
        self.check()
        return sorted(os.listdir(self.path))

    def create(self, name, data):
        """One new file. Anything but a complete new file is a fault."""

        self.check()
        problem = create_exclusive(self.path + "/" + name, data)
        if problem is not None:
            raise ConfigurationFault("%s was not written: %s" % (name, problem))

    def publish(self, name, data):
        """A temporary name first, then the name that is trusted. It never replaces a file."""

        partial, final = name + ".partial", self.path + "/" + name
        self.create(partial, data)
        if os.path.lexists(final):
            raise ConfigurationFault("%s exists already" % name)
        try:
            if os.name == "nt":
                os.rename(self.path + "/" + partial, final)
            else:
                os.link(self.path + "/" + partial, final)
                os.unlink(self.path + "/" + partial)
        except OSError as fault:
            raise ConfigurationFault("%s was not written: %s" % (name, type(fault).__name__)) from fault

    def folder(self, name):
        """A new folder in this one."""

        self.check()
        try:
            os.mkdir(self.path + "/" + name)
        except OSError as fault:
            raise ConfigurationFault("the folder %s was not made: %s" % (name, type(fault).__name__)) from fault
        return Folder(self.path + "/" + name)


def new_folder(path):
    """Make one folder that does not exist, in an ordinary one that does."""

    path = exact(path)
    above = parent_path(path)
    if above is None or above == path:
        raise ConfigurationFault("not a new folder: " + path)
    here = Folder(above)
    if os.path.lexists(path):
        raise ConfigurationFault("the work root exists already: " + path)
    return here.folder(path.rpartition("/")[2])


def separate(**places):
    """Refuse two places of which one is, or contains, the other.

    A place may be absent; then the folder above it must exist. The names are
    compared, and so are the identities of the folders and of those above them.
    """

    known = {}
    for name, path in places.items():
        path = exact(path)
        known[name.replace("_", " ")] = path, Folder(path).identities if os.path.lexists(path) else (None, *Folder(parent_path(path)).identities)
    for one, (left, above_left) in known.items():
        for two, (right, above_right) in known.items():
            if one < two and (
                same_identity(left, right) or inside_root(left, right) or inside_root(right, left)
                or above_left[0] is not None and above_left[0] in above_right or above_right[0] is not None and above_right[0] in above_left
            ):
                raise ConfigurationFault("the %s and the %s are not separate folders" % (one, two))


def own_folder():
    """Where this program itself lies: the folder of the executable, or the source tree."""

    place = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[1]
    return place.as_posix()


def belongs(path):
    """Whether a folder is, or lies in, an installed program or the work root of a run."""

    while True:
        base = path.rstrip("/") + "/"
        if os.path.lexists(base + "manifest.json") and any(name.startswith(path.rpartition("/")[2] + "_v") for name in os.listdir(path)):
            return True
        if all(os.path.lexists(base + name) for name in ("programs", "requests", "store")):
            return True
        above = parent_path(path)
        if above is None or above == path:
            return False
        path = above


def read(path, limit=READ_LIMIT):
    """The bytes of one ordinary file of at most ``limit`` bytes, in an ordinary folder."""

    path = exact(path)
    Folder(parent_path(path))
    return _bytes(path, limit)


def _bytes(path, limit):
    kind, data = read_ordinary(path, limit)
    if kind != ORDINARY or type(data) is not bytes:
        raise ConfigurationFault("not a readable ordinary file: %s (%s)" % (path, kind))
    if len(data) > limit:
        raise ConfigurationFault("a document is over the size limit: " + path)
    return data


def _entries(folder):
    """Every file below a folder, as relative paths. A link anywhere is refused."""

    found, waiting = set(), [""]
    while waiting:
        inside = waiting.pop()
        for name in sorted(os.listdir(folder + "/" + inside if inside else folder)):
            relative = inside + "/" + name if inside else name
            kind = inspect_path(folder + "/" + relative)
            if kind == DIRECTORY:
                waiting.append(relative)
            elif kind == ORDINARY:
                found.add(relative)
            else:
                raise ConfigurationFault("%s is a %s" % (relative, kind))
    return found


class Supplied:
    """One supplied program folder that is exactly its pinned release. Nothing is written to it."""

    def __init__(self, programs, program):
        self.name, self.inner = program.program, "%s_v%s" % (program.program, program.artifact_version)
        folder = exact(programs) + "/" + self.name
        if program.manifest_sha256 == "0" * 64:
            raise ConfigurationFault("no built program is pinned for " + program.component)
        if not os.path.lexists(folder):
            raise ConfigurationFault("the program %s is not supplied" % self.name)
        self.folder = Folder(folder)
        try:
            self.manifest = _bytes(folder + "/manifest.json", READ_LIMIT)
            if hashlib.sha256(self.manifest).hexdigest() != program.manifest_sha256:
                raise ConfigurationFault("its manifest is not the pinned one")
            self.files = {row["path"]: (row["sha256"], row["size"]) for row in json.loads(self.manifest)["files"]}
            if any(lexical_relative(path) is None for path in self.files):
                raise ConfigurationFault("its manifest names an unsafe path")
            if _entries(folder) != {"manifest.json"} | {self.inner + "/" + path for path in self.files}:
                raise ConfigurationFault("its files are not those of its manifest")
            for path in self.files:
                self.data(path)
        except ConfigurationFault as fault:
            raise ConfigurationFault("the program %s was refused: %s" % (self.name, fault)) from fault

    def data(self, path):
        digest, size = self.files[path]
        found = _bytes(join_relative(self.folder.path + "/" + self.inner, path), PROGRAM_FILE_LIMIT)
        if (hashlib.sha256(found).hexdigest(), len(found)) != (digest, size):
            raise ConfigurationFault("%s is not the file of its manifest" % path)
        return found

    def install(self, target):
        """Copy the listed files, each checked again, to a new folder. Returns its path."""

        top = target.folder(self.name)
        folders = {"": top.folder(self.inner)}
        for path in sorted(self.files):
            inside, _slash, name = path.rpartition("/")
            parts = inside.split("/") if inside else []
            for k, part in enumerate(parts):
                here, above = "/".join(parts[:k + 1]), "/".join(parts[:k])
                if here not in folders:
                    folders[here] = folders[above].folder(part)
            folders[inside].create(name, self.data(path))
        top.create("manifest.json", self.manifest)
        return top.path
