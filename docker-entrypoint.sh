#!/bin/sh
set -e
# If any argument is passed, run the CLI; otherwise start the GUI.
if [ $# -gt 0 ]; then
    exec python main.py "$@"
else
    exec streamlit run gui.py --server.port=8501 --server.address=0.0.0.0
fi
