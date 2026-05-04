# System Capacity Assessment

## Hardware
- **CPU:** Intel i7-9700K @ 3.60GHz, 8 cores, NO SMT (8 threads)
- **RAM:** 31GB total, ~13GB available, swap 7.3/8GB (heavy use)
- **Disk:** 916GB total, 584GB free
- **GPU:** NVIDIA RTX 2060 6GB VRAM, currently 5.3/6GB used

## Constraints
1. **GPU VRAM:** 87% used (5.3/6GB). Ollama already running. Max 1GB left for new models.
2. **RAM:** Tight. 13GB available but swap maxed. Can't load large models.
3. **CPU:** 8 cores, no hyperthreading. Good for parallel but limited threads.

## Optimizations Applied
- Model fallback: Use qwen2.5:4b or gemma3:4b ONLY (fit in 1GB VRAM)
- Batch processing: Process data in chunks, not everything in memory
- Disk-based storage: SQLite for profiles, not in-memory
- Parallel scraping: 4 concurrent threads max (50% CPU reserve)
- No GPU ML training: Use cloud for NN training, local for inference only
- Scheduled runs: Night ingestion, day analysis — avoid peak usage
