"""wmTTS GUI - Streamlit Arayuzu.

Bu dosya eski Gradio arayuzunun yerine Streamlit kullanilmaktadir.
Streamlit arayuzu icin: streamlit run streamlit_app.py
"""

import subprocess
import sys


def main():
    """Streamlit arayuzunu baslat."""
    print("wmTTS Streamlit arayuzu baslatiliyor...")
    print("Tarayicida acilacak: http://localhost:8501")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"])


if __name__ == "__main__":
    main()
