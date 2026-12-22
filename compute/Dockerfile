# Research compute image: Python 3.12 + clang (C++17, __int128). No network at run time.
FROM python@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2
RUN apt-get update && apt-get install -y --no-install-recommends clang make && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir numpy==2.2.1 ortools==9.12.4544 highspy==1.9.0
ENV PYTHONDONTWRITEBYTECODE=1
