# Install required R packages for the analysis
cat("Installing required R packages...\n")

# Set CRAN mirror
options(repos = c(CRAN = "https://cloud.r-project.org/"))

# List of required packages
packages <- c(
  "haven",          # Read Stata .dta files
  "dplyr",          # Data manipulation
  "tidyr",          # Data tidying
  "broom",          # Tidy regression output
  "lfe",            # Fixed effects regression
  "sandwich",       # Robust standard errors
  "lmtest",         # Hypothesis testing
  "marginaleffects", # Marginal effects calculation
  "ggplot2",        # Visualization
  "gridExtra",      # Multiple plots
  "stargazer",      # Regression tables
  "modelsummary",   # Modern table output
  "knitr",          # Table formatting
  "kableExtra",     # Enhanced tables
  "flextable",      # Word-compatible tables
  "officer"         # Export to Word/RTF
)

# Install packages if not already installed
for (pkg in packages) {
  if (!require(pkg, character.only = TRUE, quietly = TRUE)) {
    cat(paste("Installing", pkg, "...\n"))
    install.packages(pkg, dependencies = TRUE, quiet = FALSE)
  } else {
    cat(paste(pkg, "already installed.\n"))
  }
}

cat("\nAll packages installed successfully!\n")
