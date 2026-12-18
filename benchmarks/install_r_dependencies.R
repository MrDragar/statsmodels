# Run from the repository root with Rscript benchmarks/install_r_dependencies.R.
# Direct reference packages are pinned; dependencies come from CRAN.
lib <- ".r-library"
dir.create(lib, showWarnings=FALSE)
.libPaths(c(normalizePath(lib), .libPaths()))
repo <- Sys.getenv("CRAN_REPO", "https://cran.r-project.org")
wanted <- c(CCA="1.2.2", PMA="1.2-4", jsonlite="2.0.0")
available <- available.packages(repos=repo)
if (!nrow(available)) {
    stop("Cannot read CRAN package index from ", repo,
         "; check network access or set CRAN_REPO to another mirror")
}
for (name in names(wanted)) {
    if (requireNamespace(name, quietly=TRUE) &&
        packageVersion(name) == package_version(wanted[[name]])) next
    deps <- tools::package_dependencies(name, db=available, recursive=TRUE)[[name]]
    missing <- setdiff(deps, rownames(installed.packages()))
    if (length(missing)) install.packages(missing, repos=repo, lib=lib)
    if (name %in% rownames(available) && package_version(available[name, "Version"]) == package_version(wanted[[name]])) {
        install.packages(name, repos=repo, lib=lib)
    } else {
        url <- paste0(repo, "/src/contrib/Archive/", name, "/",
                      name, "_", wanted[[name]], ".tar.gz")
        install.packages(url, repos=NULL, type="source", lib=lib)
    }
    if (packageVersion(name) != package_version(wanted[[name]])) {
        stop("Unexpected version installed for ", name)
    }
}
print(sapply(names(wanted), function(name) as.character(packageVersion(name))))
