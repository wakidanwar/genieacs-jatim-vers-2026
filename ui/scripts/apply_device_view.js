#!/usr/bin/env node
const fs = require('fs');

function patchFile(path, replacements) {
  let s = fs.readFileSync(path, 'utf8');
  let changed = false;
  for (const { oldStr, newStr, name } of replacements) {
    if (s.includes(newStr)) { console.log('already:', name); continue; }
    if (!s.includes(oldStr)) throw new Error('not found: ' + name + ' in ' + path);
    s = s.split(oldStr).join(newStr);
    changed = true;
    console.log('patched:', name);
  }
  if (changed) fs.writeFileSync(path, s);
  return changed;
}

const jsPath = '/usr/lib/node_modules/genieacs/public/app-FOJWPRV7.js';
const cssPath = '/usr/lib/node_modules/genieacs/public/app-LU66VFYW.css';

patchFile(jsPath, [
  {
    name: 'device page wrapper',
    oldStr: 'return[p("h1",e.attrs.deviceId),r]}});var Ea=',
    newStr: 'return p("div.page-device",[p("h1",e.attrs.deviceId),r])}});var Ea='
  }
]);

let css = fs.readFileSync(cssPath, 'utf8');
const start = '/* GENIEACS_DEVICE_VIEW_START */';
const end = '/* GENIEACS_DEVICE_VIEW_END */';
const block = start + '\n' +
'#content .page-device{padding:0 0 16px;max-width:1400px}\n' +
'#content .page-device>h1{font-size:1.45rem;font-weight:700;margin:0 0 1rem;padding:.2rem 0 .65rem;border-bottom:1px solid var(--bs-border-color,#dee2e6);word-break:break-all;overflow-wrap:anywhere;color:var(--color4,#046380);letter-spacing:.01em}\n' +
'#content .page-device h2{font-size:1.05rem;margin:1.1rem 0 .55rem;padding:.55rem .85rem;color:#334155;font-weight:700;background:linear-gradient(180deg,#f8fafc 0%,#f1f5f9 100%);border:1px solid var(--bs-border-color,#dee2e6);border-left:4px solid var(--color4,#046380);border-radius:8px}\n' +
'#content .page-device h3{font-size:.98rem;margin:.75rem 0 .45rem;color:#475569;font-weight:700}\n' +
'#content .page-device h3:empty{display:none;margin:0;padding:0;height:0}\n' +
'#content .page-device .tags{display:flex;flex-wrap:wrap;gap:.4rem;margin:.2rem 0 .9rem}\n' +
'#content .page-device span.inform{display:inline-flex;flex-wrap:wrap;align-items:center;gap:.4rem}\n' +
'#content .page-device span.inform>*{margin-right:0}\n' +
'#content .page-device .actions-bar{display:flex;flex-wrap:wrap;gap:.5rem;margin:.5rem 0 .9rem}\n' +
'#content .page-device .actions-bar>button{margin:0}\n' +
'#content .page-device table.parameter-list{width:100%;max-width:100%;border-collapse:separate;border-spacing:0;margin:0 0 1rem;background:#fff;border:1px solid var(--bs-border-color,#dee2e6);border-radius:10px;overflow:hidden;box-shadow:0 1px 2px rgba(15,23,42,.04)}\n' +
'#content .page-device table.parameter-list th{width:260px;min-width:170px;padding:.65em .9em;text-align:left;white-space:nowrap;color:#475569;font-weight:600;background:#f8fafc;border-bottom:1px solid #e9eef3;vertical-align:top;line-height:1.45}\n' +
'#content .page-device table.parameter-list td{padding:.65em .9em;border-bottom:1px solid #e9eef3;vertical-align:top;line-height:1.45;word-break:break-word;overflow-wrap:anywhere;color:#1f2937;background:#fff}\n' +
'#content .page-device table.parameter-list tr:last-child>th,#content .page-device table.parameter-list tr:last-child>td{border-bottom:none}\n' +
'#content .page-device table.parameter-list tbody>tr:hover>th{background:#f1f5f9}\n' +
'#content .page-device table.parameter-list tbody>tr:hover>td{background:#fbfdff}\n' +
'#content .page-device table.parameter-list td:empty::before{content:"-";color:#94a3b8}\n' +
'#content .page-device table.table{width:100%;margin:0 0 1rem;background:#fff;border:1px solid var(--bs-border-color,#dee2e6);border-radius:10px;border-collapse:separate;border-spacing:0;overflow:hidden;box-shadow:0 1px 2px rgba(15,23,42,.04)}\n' +
'#content .page-device table.table th{background:#f8fafc;color:#475569;font-weight:600;border-bottom:1px solid #e2e8f0}\n' +
'#content .page-device table.table th,#content .page-device table.table td{padding:.55em .75em;vertical-align:top;line-height:1.45}\n' +
'#content .page-device table.table td{white-space:normal;overflow:visible;text-overflow:clip;max-width:none;word-break:break-word;overflow-wrap:anywhere;border-bottom:1px solid #eef2f6}\n' +
'#content .page-device table.table tbody>tr:last-child>td{border-bottom:none}\n' +
'#content .page-device table.table tbody>tr:hover>td{background:#f8fafc}\n' +
'#content .page-device .container-full-width{margin:.25rem 0 .75rem}\n' +
'#content .page-device .container-right{float:none;clear:both;margin:.25rem 0 .75rem}\n' +
'#content .page-device .all-parameters{margin:.5rem 0 1rem;padding:.85rem;border:1px solid var(--bs-border-color,#dee2e6);border-radius:10px;background:#fff;box-shadow:0 1px 2px rgba(15,23,42,.04)}\n' +
'#content .page-device .all-parameters>input{max-width:100%;width:100%;box-sizing:border-box;margin-bottom:.6rem}\n' +
'#content .page-device .all-parameters>.parameter-list{height:280px;border:1px solid #e9eef3;border-radius:8px;background:#fff;overflow:auto}\n' +
'#content .page-device .all-parameters .parameter{font-size:.92rem}\n' +
'#content .page-device .device-faults,#content .page-device .faults{margin:0 0 1rem}\n' +
'#content .page-device .device-faults table.table,#content .page-device .faults table.table{margin-bottom:0}\n' +
'#content .page-device a{word-break:break-word}\n' +
'#content .page-device .warning,#content .page-device .error{border-radius:6px}\n' +
'@media (max-width: 900px){#content .page-device{max-width:100%}#content .page-device table.parameter-list,#content .page-device table.parameter-list tbody,#content .page-device table.parameter-list tr,#content .page-device table.parameter-list th,#content .page-device table.parameter-list td{display:block;width:100%;box-sizing:border-box;white-space:normal}#content .page-device table.parameter-list th{min-width:0;border-bottom:0;padding:.65em .85em .2em;background:#f8fafc}#content .page-device table.parameter-list td{padding:.1em .85em .7em}#content .page-device table.parameter-list tr{border-bottom:1px solid #e9eef3}#content .page-device table.parameter-list tr:last-child{border-bottom:none}#content .page-device table.parameter-list tr:last-child>td{border-bottom:none}}\n' +
'@media (max-width: 600px){#content .page-device>h1{font-size:1.25rem}#content .page-device h2{font-size:1rem;padding:.5rem .7rem}#content .page-device .all-parameters{padding:.7rem}#content .page-device .all-parameters>.parameter-list{height:240px}}\n' +
end;
const re = /\/\* GENIEACS_DEVICE_VIEW_START \*\/[\s\S]*?\/\* GENIEACS_DEVICE_VIEW_END \*\//;
if (css.includes(start) && css.includes(end)) {
  const replaced = css.replace(re, block);
  if (replaced !== css) { fs.writeFileSync(cssPath, replaced); console.log('patched: device view css'); }
  else console.log('already: device view css');
} else {
  if (!css.endsWith('\n')) css += '\n';
  css += block + '\n';
  fs.writeFileSync(cssPath, css);
  console.log('patched: device view css appended');
}
console.log('done');
