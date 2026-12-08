# QC pipeline (practice project)

A small daily QC pipeline that checks VA work against an SOP, one client at a time.

- `qc_refunds.py`: rules R1-R3 for the refund SOP (one function per rule)
- `run_all.py`: runs QC for every active client in `clients.json`, skips clients already posted today, and keeps going if one client fails
- Run: `python run_all.py`
- Add a client: put their data in `clients/<name>/` and add a line to `clients.json`
