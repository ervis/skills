#!/usr/bin/env node
'use strict';

// Copies every published skill into the skill directories each agent harness
// reads, and the published Claude Code subagents into ~/.claude/agents.
// Dependency-free on purpose: `npx @ervis/skills` has to work on a fresh laptop
// with nothing but Node.

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const PKG_ROOT = path.resolve(__dirname, '..');
const SKILLS_ROOT = path.join(PKG_ROOT, 'skills');
const AGENTS_ROOT = path.join(PKG_ROOT, 'agents');
const MARKER = '.ervis-skills';
// An agent is one file, so it cannot hold a marker file like a skill does.
// This YAML comment goes on the second line, inside the frontmatter, where
// Claude Code ignores it and it never reaches the agent's prompt.
const AGENT_MARKER = '# Managed by @ervis/skills; re-run the installer to update.';
const FRONTMATTER = /^---\r?\n([\s\S]*?)\r?\n---\r?\n/;
const SKIP_BUCKETS = new Set(['deprecated', 'in-progress', 'draft', 'internal']);
const DEFAULT_TARGETS = [
  path.join(os.homedir(), '.claude', 'skills'),
  path.join(os.homedir(), '.agents', 'skills'),
];
const DEFAULT_AGENT_TARGETS = [path.join(os.homedir(), '.claude', 'agents')];
// The published subagents are the agents/<name>/ entries of "files" in
// package.json: what the package ships is what it installs, and a dev checkout
// with more agents installs the same set.
const PUBLISHED_AGENTS = require(path.join(PKG_ROOT, 'package.json'))
  .files.map((f) => /^agents\/([^/]+)\/?$/.exec(f))
  .filter(Boolean)
  .map((m) => m[1]);

const USAGE = `Usage: ervis-skills [options]

Installs Ervis Zyka's agent skills into ~/.claude/skills and ~/.agents/skills,
and the Claude Code subagents the skills need into ~/.claude/agents.
Re-run it any time to update; copies it made earlier are replaced in place.

Options:
  --target <dir>         Install skills into <dir> instead of the defaults
                         (repeatable). Without --agents-target, installs no
                         subagents.
  --agents-target <dir>  Install subagents into <dir> instead of
                         ~/.claude/agents (repeatable)
  --dry-run              Print what would happen and change nothing
  --force                Also replace skills and subagents it did not install
                         (real dirs and files, symlinks)
  -h, --help             Show this help
`;

function parseArgs(argv) {
  const opts = { targets: [], agentTargets: [], dryRun: false, force: false };
  const dirFlags = { '--target': opts.targets, '--agents-target': opts.agentTargets };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const eq = a.indexOf('=');
    const flag = eq === -1 ? a : a.slice(0, eq);
    if (a === '--dry-run') opts.dryRun = true;
    else if (a === '--force') opts.force = true;
    else if (a === '-h' || a === '--help') opts.help = true;
    else if (dirFlags[flag]) {
      const v = eq === -1 ? argv[++i] : a.slice(eq + 1);
      if (!v) throw new Error(`${flag} needs a directory`);
      dirFlags[flag].push(path.resolve(v));
    } else throw new Error(`unknown option: ${a}`);
  }
  // --target replaces every default, so trying the installer on a scratch
  // directory never writes subagents into the real ~/.claude.
  if (opts.agentTargets.length === 0 && opts.targets.length === 0) opts.agentTargets = DEFAULT_AGENT_TARGETS;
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

// Reads the published subagents and checks each one before anything is
// written. Claude Code silently ignores an agent file without a `name`, so a
// missing or wrong name would install an agent nobody can call.
function findAgents() {
  return PUBLISHED_AGENTS.map((name) => {
    const src = path.join(AGENTS_ROOT, name, 'AGENT.md');
    if (!fs.existsSync(src)) throw new Error(`published agent "${name}" is missing: ${src}`);
    const text = fs.readFileSync(src, 'utf8');
    const fm = FRONTMATTER.exec(text);
    if (!fm) throw new Error(`${src}: no YAML frontmatter`);
    const field = (key) => (new RegExp(`^${key}:[ \\t]*(.*?)\\s*$`, 'm').exec(fm[1]) || [])[1];
    if (field('name') !== name) throw new Error(`${src}: frontmatter name "${field('name') || ''}" != directory "${name}"`);
    if (!field('description')) throw new Error(`${src}: missing 'description'`);
    return { name, src, text };
  });
}

function isOurAgent(file) {
  const fm = FRONTMATTER.exec(fs.readFileSync(file, 'utf8'));
  return Boolean(fm) && fm[1].split(/\r?\n/).includes(AGENT_MARKER);
}

function installAgent(agent, targetDir, opts) {
  const dest = path.join(targetDir, `${agent.name}.md`);
  const st = lstatOrNull(dest);
  let action = 'install';
  if (st) {
    const ours = st.isFile() && isOurAgent(dest);
    if (!ours && !opts.force) {
      return `skipped   ${dest} (not installed by ervis-skills; use --force to replace)`;
    }
    action = 'update';
  }
  if (opts.dryRun) return `would ${action}   ${dest}`;
  fs.mkdirSync(targetDir, { recursive: true });
  // Write next to the destination, then rename over it: an update is atomic,
  // and the staging name does not end in .md, so Claude Code never loads it.
  const staging = path.join(targetDir, `.${agent.name}.md.${process.pid}.tmp`);
  try {
    fs.writeFileSync(staging, agent.text.replace(/^---\r?\n/, (open) => `${open}${AGENT_MARKER}\n`), { flag: 'wx' });
    fs.renameSync(staging, dest);
  } finally {
    fs.rmSync(staging, { force: true });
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
  let agents;
  try {
    agents = findAgents();
  } catch (e) {
    process.stderr.write(`error: ${e.message}\n`);
    return 1;
  }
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
  for (const targetDir of opts.agentTargets) {
    for (const agent of agents) console.log(installAgent(agent, targetDir, opts));
  }
  return 0;
}

process.exitCode = main();
