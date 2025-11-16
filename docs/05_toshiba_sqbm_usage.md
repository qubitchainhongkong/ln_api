## Toshiba SQBM+ usage

Two access modes:
1. Via Amplify ToshibaClient:
   - Install Amplify (`pip install amplify`)
   - Set `SQBM_ENDPOINT` to your SQBM+ service URL
   - Use backend `toshiba_sqbm`
2. Direct SQBM+ API / Azure Quantum SDK:
   - Refer to official SQBM+ or Azure Quantum documentation for authentication and solver selection
   - Extend `engines/toshiba_sqbm.py` accordingly

CLI:
```bash
poetry run ln-qr demo --backend toshiba_sqbm
```


