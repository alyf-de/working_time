---
title: For Developers
order: 90
roles:
  - System Manager
---

## Working time from employment contracts

This app has no employment contracts. Another app can supply the expected working time of each day with the hook `working_time_per_day` in its `hooks.py`:

```python
working_time_per_day = "my_app.contracts.get_working_time_per_day"
```

The hook is a function with this signature:

```python
def get_working_time_per_day(employee: str, from_date: date, to_date: date) -> dict[date, float]: ...
```

It returns the working time in seconds for each date that a contract covers. Leave out the dates without a contract. A date with the value `0` is not a working day.

If more than one app sets the hook, the app uses the last one.

[ERPNext Germany](https://github.com/alyf-de/erpnext_germany) sets this hook from its **Employment Contract**.
