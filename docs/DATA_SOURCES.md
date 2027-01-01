# Source inventory and acquisition
- SETAD official portal: https://setadiran.ir ; public notice board: https://fe.setadiran.ir/centralboard/#/central-board-0 . Access and publication rights need verification.
- Contract registry candidate: https://cdb.mporg.ir (availability and permission unverified).
- ساتع: confirm exact service, owner, data fields and approved API/export; do not infer identity.
- Sajat (qualification): potential approved integration, not connected or verified.
- Open Contracting Partnership Data Registry: https://data.open-contracting.org/en/ — public procurement datasets in OCDS JSON/CSV/Excel. International benchmarking, not Iranian eligibility ground truth. Standard: https://www.open-contracting.org/data-standard/ .
Verified international source candidate: [United Kingdom Contracts Finder](https://data.open-contracting.org/en/publication/128), published under [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/), available yearly in compressed JSONL, CSV and Excel. Source register reports known quality issues and no tenderer records; not ground truth for bid eligibility. No actual data downloaded in this checkpoint. For a legally acquired OCDS JSON or JSONL/GZIP:
```bash
python -m scripts.import_public path/to/public.json --source-url https://actual.publisher.example/file.json --authorization "actual license or written authorization"
```
Replace illustrative source/authorization with actual source evidence. Script writes minimized public notice metadata and provenance manifest under ignored data/real/local. Operator verification remains false; independently verify source URL, export authenticity, rights, and capture date before use. No bids, personal contacts or private documents are imported. Never use international data as Iranian screening labels. Authoritative labeled real cases from the beneficiary are needed for external validation.


## v0.3 source-inspired synthetic dataset
See SIMULATION_PROFILE.md for publicly observed field inspiration and clearly assumed fields. No portal records retrieved. Dataset and models reproducible locally; do not treat the generator as real calibration.
