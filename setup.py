# -*- coding: ISO-8859-1 -*-
# setup.py: the distutils script
#
import os
import sys

from setuptools import Extension
from setuptools import setup

HERE = os.path.dirname(os.path.abspath(__file__))

sources = [os.path.join('src', source)
           for source in ["module.c", "connection.c", "cursor.c", "cache.c",
                          "microprotocols.c", "prepare_protocol.c",
                          "statement.c", "util.c", "row.c", "blob.c"]]
include_dirs = []
libraries = []


def have_amalgamation():
    return all(os.path.exists(os.path.join(HERE, f))
               for f in ('sqlite3.c', 'sqlite3.h'))


def fetch_amalgamation():
    sys.path.insert(0, os.path.join(HERE, 'build-scripts'))
    import fetch_source
    fetch_source.download()

# PYSQLITE3_NO_DOWNLOAD=1        skip the download (offline / packaging)
# PYSQLITE3_ALLOW_SYSTEM_SQLITE=1  link the host's libsqlite3 on purpose
if not have_amalgamation() and os.environ.get('PYSQLITE3_NO_DOWNLOAD') != '1':
    try:
        fetch_amalgamation()
    except Exception as exc:
        raise SystemExit(
            "\npysqlite3: could not fetch the pinned SQLite amalgamation."
            "\n\n    %s"
            "\n\nThis build needs it and will not fall back to the host's"
            "\nlibsqlite3. Fetch it by hand and re-run:"
            "\n\n    python build-scripts/fetch_source.py"
            "\n\nOr link the system library on purpose:"
            " PYSQLITE3_ALLOW_SYSTEM_SQLITE=1\n" % exc)

if have_amalgamation():
    sources.append('sqlite3.c')
    include_dirs.append('.')
elif os.environ.get('PYSQLITE3_ALLOW_SYSTEM_SQLITE') == '1':
    libraries = ['sqlite3']
else:
    raise SystemExit(
        "\npysqlite3: refusing to build without the pinned SQLite amalgamation."
        "\n\nDownloads are disabled (PYSQLITE3_NO_DOWNLOAD=1) and sqlite3.c is"
        "\nnot present. Fetch it first:"
        "\n\n    python build-scripts/fetch_source.py"
        "\n\nOr link the system library on purpose:"
        " PYSQLITE3_ALLOW_SYSTEM_SQLITE=1\n")

extensions = [
    Extension(
        'pysqlite3._sqlite3',
        sources=sources,
        include_dirs=include_dirs,
        define_macros=[
            ('MODULE_NAME', '"pysqlite3.dbapi2"'),
            ('SQLITE_ALLOW_COVERING_INDEX_SCAN', 1),
            ('SQLITE_ENABLE_FTS3', 1),
            ('SQLITE_ENABLE_FTS3_PARENTHESIS', 1),
            ('SQLITE_ENABLE_FTS4', 1),
            ('SQLITE_ENABLE_FTS5', 1),
            ('SQLITE_ENABLE_JSON1', 1),
            ('SQLITE_ENABLE_LOAD_EXTENSION', 1),
            ('SQLITE_ENABLE_MATH_FUNCTIONS', 1),
            ('SQLITE_ENABLE_RTREE', 1),
            ('SQLITE_ENABLE_STAT4', 1),
            ('SQLITE_ENABLE_UPDATE_DELETE_LIMIT', 1),
            ('SQLITE_SOUNDEX', 1),
            ('SQLITE_USE_URI', 1),
            ('SQLITE_TEMP_STORE', 3),
            ('SQLITE_MAX_VARIABLE_NUMBER', 250000),
            ('SQLITE_MAX_MMAP_SIZE', 2**40),
        ],
        libraries=libraries,
    ),
]

setup(ext_modules=extensions)
