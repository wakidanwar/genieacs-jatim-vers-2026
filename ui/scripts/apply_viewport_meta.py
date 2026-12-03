#!/usr/bin/env python3
import sys, pathlib, datetime, shutil

target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/usr/lib/node_modules/genieacs/bin/genieacs-ui')
s = target.read_text(encoding='utf-8', errors='replace')
old = '''<!DOCTYPE html>
  <html>
    <head>
      <title>GenieACS</title>
      <link rel="shortcut icon" type="image/png" href="${Ds}" />
      <link rel="stylesheet" href="${Ls}">
    </head>'''
new = '''<!DOCTYPE html>
  <html>
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>GenieACS</title>
      <link rel="shortcut icon" type="image/png" href="${Ds}" />
      <link rel="stylesheet" href="${Ls}">
    </head>'''
if 'name="viewport"' in s:
    print('already: viewport meta')
    sys.exit(0)
if old not in s:
    print('not found: viewport template in', target, file=sys.stderr)
    sys.exit(1)
bak = target.with_name(target.name + '.before-viewport.' + datetime.datetime.now().strftime('%Y%m%d%H%M%S'))
shutil.copy2(target, bak)
target.write_text(s.replace(old, new), encoding='utf-8')
print('patched: viewport meta')
print('backup:', bak)
