# clont cloud waste check

github action for [clont](https://github.com/clont-app/clont): one read-only scan of
your aws accounts, kubernetes clusters and vmware, then fail the run if it finds
something critical. findings and the monthly savings land in the job summary.

```yaml
name: cloud waste
on:
  schedule: [{ cron: "0 6 * * 1" }]
  workflow_dispatch:

permissions:
  id-token: write   # oidc into aws
  contents: read

jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/clont-ci
          aws-region: us-east-1
      - uses: clont-app/clont-action@v1
        with:
          config: clont.yaml
```

the role clont assumes is read-only — every call is a `describe` / `get` / `list`.
see [iam.md](https://github.com/clont-app/clont/blob/master/docs/iam.md) and
[configuration.md](https://github.com/clont-app/clont/blob/master/docs/configuration.md).

## inputs

- `config` — path to `clont.yaml`, default `clont.yaml`
- `version` — clont version from pypi, default latest
- `fail-on-critical` — fail on a critical finding, default `true`
- `report` — json summary path, default `clont-report.json`
- `python-version` — default `3.14`

## outputs

- `critical` — number of critical events
- `savings` — estimated monthly savings, e.g. `494.34 USD`
- `report` — path to the json summary

the scan runs one real cycle, so any channels in your config (slack, discord,
telegram) get the alerts too. leave them out of the ci config if you only want
the job summary.
