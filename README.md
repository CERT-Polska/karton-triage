# karton-triage

[Recorded Future Sandbox (Triage)](https://tria.ge/) integration with [Karton](https://github.com/CERT-Polska/karton).

Its job is to take a task with a sample to analyze, submit it to the Triage sandbox
and bring the results back to the Karton pipeline: analysis results are attached
to the sample as the `triage` attribute.

**Consumes:**
```json
{
    "type": "triage"
},
{
    "type": "triage-submission"
}
```

**Produces:**
```json
{
    "type": "triage-submission"
},
{
    "type": "sample",
    "stage": "analyzed"
}
```

Result payload follows the scheme below:

```json
{
    "sample": ...,
    "attributes": {
        "triage": [{
            "karton_id": "<root uid>",
            "submission_id": "<Triage submission id>",
            "analysis": ...,
            "extracted": ...,
            "targets": ...,
            "task_ids": ["behavioral1", "behavioral2", "static1"],
        }],
    },
},
```

Values `analysis`, `extracted`, `targets` and `task_ids` (`tasks[].name`) are extracted from Overview Report. See also [Overview Report scheme on tria.ge/docs](https://tria.ge/docs/cloud-api/overview-report/)

## Usage

Make sure you have set up the core Karton system: https://github.com/CERT-Polska/karton

Modify your `karton.ini` configuration to point at your Karton instance and set the
`triage` section (see [Configuration](#configuration)), then:

```shell
$ pip install karton-triage

$ karton-triage
```

## Configuration

The service reads its own `[triage]` section from `karton.ini`:

```diff
 ...

+ [triage]
+ api_key = <redacted>
```

- `api_key` (or env `KARTON_TRIAGE_API_KEY`) is your [Triage API key](https://tria.ge/docs)

- `base_url` (or env `KARTON_TRIAGE_BASE_URL`) is optional and defaults to the public cloud (`https://tria.ge/api/v0`).
Set it only if you use a different Triage deployment, e.g. the vendor's private
cloud (`https://private.tria.ge/api/v0`).

Any of these values can also be provided through environment variables, using
karton's standard `KARTON_<SECTION>_<KEY>` scheme (e.g. `KARTON_TRIAGE_API_KEY`).

Karton connection details (Gateway URL, S3, authorization tokens) go to `karton.ini`,
see the [service configuration docs](https://karton-core.readthedocs.io/en/latest/service_configuration.html).

**Authorization (Karton 6.1+):** if your Karton instance enforces service authorization,
generate the claims specification for this service and issue a token:

```shell
$ karton-auth claims karton.triage | karton-auth issue
```

See [getting started](https://karton-core.readthedocs.io/en/latest/getting_started.html#service-configuration)
for the full flow (keypair generation, JWKS for the Gateway, token placement in `karton.ini`).

**Network:** apart from the Karton backend itself, the only outgoing connection this
service makes is to the Triage API ([documentation](https://tria.ge/docs)).

<img width="1920" height="428" alt="image" src="https://github.com/user-attachments/assets/d0d4e35f-8914-4322-b438-0ff6061c428a" />
