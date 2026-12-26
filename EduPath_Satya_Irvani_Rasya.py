"""Titik masuk EduPath untuk Streamlit dan peluncur lokal Windows."""
try:
    from streamlit.runtime.scriptrunner import get_script_run_ctx
except ImportError:
    get_script_run_ctx = None

if get_script_run_ctx and get_script_run_ctx() is not None:
    from edupath.views import run
else:
    from edupath.offline import run

run()
