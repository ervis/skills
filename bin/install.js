#!/usr/bin/env node
'use strict';

// Copies every published skill into the skill directories each agent harness
// reads. Dependency-free on purpose: `npx @ervis/skills` has to work on a fresh
// laptop with nothing but Node.

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const PKG_ROOT = path.resolve(__dirname, '..');
const SKILLS_ROOT = path.join(PKG_ROOT, 'skills');
const MARKER = '.ervis-skills';
const SKIP_BUCKETS = new Set(['deprecated', 'in-progress', 'draft']);
const DEFAULT_TARGETS = [
  path.join(os.homedir(), '.claude', 'skills'),
  path.join(os.homedir(), '.agents', 'skills'),
];

const USAGE = `Usage: ervis-skills [options]

Installs Ervis Zyka's agent skills into ~/.claude/skills and ~/.agents/skills.
Re-run it any time to update; copies it made earlier are replaced in place.

Options:
  --target <dir>  Install into <dir> instead of the defaults (repeatable)
  --dry-run       Print what would happen and change nothing
  --force         Also replace skills it did not install (real dirs, symlinks)
  -h, --help      Show this help
`;

function parseArgs(argv) {
  const opts = { targets: [], dryRun: false, force: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--dry-run') opts.dryRun = true;
    else if (a === '--force') opts.force = true;
    else if (a === '-h' || a === '--help') opts.help = true;
    else if (a === '--target') {
      const v = argv[++i];
      if (!v) throw new Error('--target needs a directory');
      opts.targets.push(path.resolve(v));
    } else if (a.startsWith('--target=')) {
      opts.targets.push(path.resolve(a.slice('--target='.length)));
    } else throw new Error(`unknown option: ${a}`);
  }
  if (opts.targets.length === 0) opts.targets = DEFAULT_TARGETS;
  return opts;
}

function findSkills(dir, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (!entry.isDirectory() || entry.name === 'node_modules') continue;
    if (SKIP_BUCKETS.has(entry.name)) continue;
    const full = path.join(dir, entry.name);
    if (fs.existsSync(path.join(full, 'SKILL.md'))) out.push({ name: entry.name, src: full });
    else findSkills(full, out);
  }
  return out;
}

function lstatOrNull(p) {
  try {
    return fs.lstatSync(p);
  } catch (e) {
    if (e.code === 'ENOENT') return null;
    throw e;
  }
}

function install(skill, targetDir, opts) {
  const dest = path.join(targetDir, skill.name);
  const st = lstatOrNull(dest);
  let action = 'install';
  if (st) {
    const ours = st.isDirectory() && fs.existsSync(path.join(dest, MARKER));
    if (!ours && !opts.force) {
      return `skipped   ${dest} (not installed by ervis-skills; use --force to replace)`;
    }
    action = 'update';
  }
  if (opts.dryRun) return `would ${action}   ${dest}`;
  fs.mkdirSync(targetDir, { recursive: true });
  const staging = fs.mkdtempSync(path.join(targetDir, `.${skill.name}-`));
  const backup = `${staging}.old`;
  try {
    fs.cpSync(skill.src, staging, { recursive: true });
    fs.writeFileSync(path.join(staging, MARKER), 'Managed by @ervis/skills; re-run the installer to update.\n');
    if (st) fs.renameSync(dest, backup);
    try {
      fs.renameSync(staging, dest);
    } catch (e) {
      if (st) fs.renameSync(backup, dest);
      throw e;
    }
    if (st) fs.rmSync(backup, { recursive: true, force: true });
  } finally {
    fs.rmSync(staging, { recursive: true, force: true });
  }
  return `${action === 'install' ? 'installed' : 'updated'}`.padEnd(10) + dest;
}

function main() {
  let opts;
  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (e) {
    process.stderr.write(`error: ${e.message}\n\n${USAGE}`);
    return 2;
  }
  if (opts.help) {
    process.stdout.write(USAGE);
    return 0;
  }
  const skills = findSkills(SKILLS_ROOT);
  if (skills.length === 0) {
    process.stderr.write(`error: no skills found under ${SKILLS_ROOT}\n`);
    return 1;
  }
  const seen = new Map();
  for (const skill of skills) {
    if (seen.has(skill.name)) {
      process.stderr.write(`error: duplicate skill name "${skill.name}": ${seen.get(skill.name)} and ${skill.src}\n`);
      return 1;
    }
    seen.set(skill.name, skill.src);
  }
  for (const targetDir of opts.targets) {
    for (const skill of skills) console.log(install(skill, targetDir, opts));
  }
  return 0;
}

process.exitCode = main();
