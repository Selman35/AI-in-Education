# JupyterHub study deployment

This document describes the expected file layout and integration points for the
JupyterLab extension deployment for the study. It is intended for the JupyterHub
and storage administrators.

## Expected locations

Student notebooks are provisioned separately from research logs:

```text
/srv/scistor/ai_in_education/
├── students/
│   └── <participant_id>/
│       └── <participant_id>_study.ipynb
└── logs/
    ├── changes/
    ├── versions/
    └── cell_versions/
```

For the provisioned notebook `aaa100_study.ipynb`, the extension writes these
files:

```text
/srv/scistor/ai_in_education/logs/changes/aaa100_study.ipynb.log
/srv/scistor/ai_in_education/logs/versions/aaa100_study.ipynb.log
/srv/scistor/ai_in_education/logs/cell_versions/aaa100_study.ipynb.jsonl
```

## Required extension setting

IT should centrally configure the extension's `loggingRoot` setting as:

```text
/srv/scistor/ai_in_education/logs/
```

The setting should be locked so students cannot redirect or change the logging
destination. This direct path replaces the previous requirement to mount or map
a `logs/` directory into each JupyterHub environment.

## Extension behaviour

The extension uses the provisioned notebook filename as the log key. The
participant identifier is therefore controlled by research staff when the
notebook is created, rather than by a student's JupyterHub username or a
notebook cell.

The extension creates `changes/`, `versions/`, and `cell_versions/` under the
configured logging root when they do not already exist. It writes chronological
activity/diff logs, human-readable source snapshots, and structured cell
snapshots in the existing repository formats.

Outside JupyterHub, the setting defaults to `internal_diff_logs/` for local
development.

## Requirements to confirm before deployment

- Student workspaces are provisioned under `students/<participant_id>/`.
- The extension's `loggingRoot` setting is centrally configured as
  `/srv/scistor/ai_in_education/logs/` and locked for students.
- The extension can create and append files in the three log categories.
- Students can work normally in their own workspace but cannot browse, edit, or
  delete research logs.
- Authorised researchers can access the raw logs.

The current extension writes through JupyterLab's Contents API. The staging
deployment should therefore verify that the chosen storage and permission model
supports logging without exposing research data to students.

## Notebook provisioning

Research staff can provision a participant notebook into a student workspace
with:

```bash
python tools/create_pilot_notebook.py aaa100 \
  --student-id aaa100 \
  --student-workspaces-root /srv/scistor/ai_in_education/students
```

This creates:

```text
/srv/scistor/ai_in_education/students/aaa100/aaa100_study.ipynb
```

`aaa100` is a pseudonymous participant identifier. It determines both the
provisioned notebook filename and its server-side log filenames.

## Staging acceptance check

Before participant sessions, test with one staging account:

1. Open the provisioned notebook and edit an answer cell.
2. Run one successful cell and one cell that produces an error.
3. Confirm the three `aaa100_study` log files are created in the
   intended categories.
4. Refresh JupyterLab, make another edit, and confirm the log continues with
   the next save number.
5. Confirm the staging student account cannot browse or change the log data.
