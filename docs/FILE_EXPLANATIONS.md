# File Explanations

## Producer
- event_generator.py = creates streaming food production events
- main.py = HTTP service, Cloud Run-ready

## Processor
- validator.py = schema and business validation
- scd_lookup.py = SCD Type 2 historical lookup
- transformer.py = enrichment and compliance logic
- writer.py = Bronze/Silver writes
- main.py = end-to-end event processing

## Local Simulator
- local_pubsub.py = Pub/Sub simulation
- local_storage.py = local Bronze/Silver/Gold file writes
- run_local_pipeline.py = end-to-end pipeline execution
