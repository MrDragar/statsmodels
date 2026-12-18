FROM python:3.13-slim-trixie
ENV DEBIAN_FRONTEND=noninteractive \
    OPENBLAS_NUM_THREADS=1 \
    OMP_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    SETUPTOOLS_SCM_PRETEND_VERSION=0.16.0.dev0+submission \
    PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gfortran r-base r-base-dev octave ca-certificates \
    libcurl4-openssl-dev libssl-dev libxml2-dev \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install -r requirements.txt
COPY benchmarks/install_r_dependencies.R benchmarks/
RUN Rscript benchmarks/install_r_dependencies.R
COPY . .
RUN python -m pip install --no-build-isolation -e . -Ccompile-args=-j2
CMD ["python", "-m", "pytest", "-q", "statsmodels/multivariate/tests/test_cancorr.py", "statsmodels/multivariate/tests/test_cancorr_ridge.py", "statsmodels/multivariate/tests/test_cancorr_cv.py", "statsmodels/multivariate/tests/test_cancorr_permutation.py", "submission_tests"]
