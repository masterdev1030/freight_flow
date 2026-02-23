# FreightFlow

Intermodal freight logistics planning toolkit. Handles multi-modal shipment routing,
cargo classification, trade compliance, document generation, and cost analysis.

## Setup

```
pip install -r requirements.txt
```

## Usage

```bash
# get a shipping quote
python main.py quote --origin CNSHA --dest NLRTM --weight 18000 --cargo-type general

# find optimal route
python main.py route --origin CNSHA --dest USNYC --priority cost --modes ocean,truck

# check compliance
python main.py comply --hs-code 8471.30 --origin CN --dest US --value 50000

# generate documents
python main.py generate-docs --type bol --shipment-id SHP-2026-00142

# track a shipment
python main.py track --shipment-id SHP-2026-00142
```

## Project Structure

- `core/` - domain models and shared types
- `routing/` - route calculation and optimization
- `carriers/` - carrier-specific logic per transport mode
- `cargo/` - cargo handling, packing, hazmat classification
- `compliance/` - customs, tariffs, sanctions screening
- `documents/` - shipping document generation
- `tracking/` - shipment lifecycle tracking
- `analytics/` - cost breakdowns, emissions, reports
- `utils/` - geo math, currency, unit conversion
- `cli/` - command-line interface
- `config/` - app configuration
- `data/` - static reference data (ports, HS codes, etc.)

## Running Tests

```
pytest tests/ -v
```
