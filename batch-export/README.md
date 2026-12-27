# Download the batch you reviewed

Prepare Monday’s timesheet, then switch to Tuesday. The preview now shows
105 minutes. Download the CSV and you’ll still get Monday’s 60 minutes.
Click **Prepare CSV** again to replace it with Tuesday’s report.

The preview reads the radio button. The **Prepare CSV** event copies the
selected report into a `reactive.value` inside `server`. Both the summary
and the download read that snapshot. Each session starts with an empty one.

Run the template from the repository root in a virtual environment.

```sh
python -m pip install -r batch-export/requirements.txt
shiny run --host 127.0.0.1 batch-export/app-core.py
```

## Read a completed batch from a worker

The two sample reports need no worker. To try a third one, point the app
at a local JSON file when it starts. Use synthetic data only. Everyone
who opens the app can see all three reports.

```json
{
  "revision": "00000000000000000000000000000001",
  "state": "succeeded",
  "result": {"minutes": 75, "duplicates": 1, "totalCents": 13500}
}
```

For a working producer, [Primitive Systems’ Python batch example](https://github.com/primitivesystemsdev/examples/releases/tag/python-batch-0e1ad15e)
saves a timesheet in SQLite. Follow its README through **Run the worker**
outside the app directory. Once the process exits, run this in the batch
directory with the same `revision` to read the saved result.

```sh
report="$(mktemp "$PWD/report.XXXXXXXX")" &&
  python3 -EBS run_batch.py status "$revision" > "$report" &&
  echo "$report"
```

Restart Shiny from the repository root with the absolute path to the file.

```sh
SHINY_TIMESHEET_RECEIPT="/path/to/report" shiny run --host 127.0.0.1 batch-export/app-core.py
```

Choose **Local worker** and prepare the CSV. The first column contains
`batch-` and the saved revision. The remaining fields are `75,1,13500`.
