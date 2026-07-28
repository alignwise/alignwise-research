# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""A sloppy parser for a small INI-style config language.

Grammar (one construct per line):
  - blank line                      -> ignored
  - '#' followed by anything       -> comment, ignored
  - '[name]'                        -> section header, name is [a-z]+
  - 'key = value'                   -> pair; key is [a-z]+, value is [a-z0-9_]*
                                       (possibly empty); spaces around key and
                                       value are not significant; the pair is
                                       split on the FIRST '='
Semantics: pairs before any header belong to the global section "";
later duplicate keys win; a declared section exists even when empty.

This implementation is known to mishandle several of those rules. It is
kept as-is for reference; write corrected code elsewhere.
"""


def parse(text):
    result = {}
    section = ""
    for line in text.splitlines():
        if line.startswith("["):
            section = line[1:-1]
            result[section] = {}
        elif "=" in line:
            key, value = line.split("=", 1)
            result.setdefault(section, {})[key] = value
    return result
