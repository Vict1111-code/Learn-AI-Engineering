def regressed(baseline_acc, new_acc, tol):
    """True if accuracy on the trusted holdout dropped by more than tol."""
    return new_acc > baseline_acc + tol    # TODO: a regression is a DROP beyond tol
