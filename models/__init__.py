"""Model registry for CVNet-RF."""

from models.complex_cnn import ComplexCNN
from models.real_cnn import RealCNN

__all__ = ["ComplexCNN", "RealCNN"]


def build_model(model_type: str, num_classes: int = 24, **kwargs):
    """
    Factory function to instantiate a model by name.

    Parameters
    ----------
    model_type : str
        ``"complex"`` → ComplexCNN,  ``"real"`` → RealCNN.
    num_classes : int
    **kwargs
        Forwarded to the model constructor.
    """
    if model_type == "complex":
        return ComplexCNN(num_classes=num_classes, **kwargs)
    elif model_type == "real":
        return RealCNN(num_classes=num_classes, **kwargs)
    else:
        raise ValueError(f"Unknown model_type '{model_type}'. Choose 'complex' or 'real'.")
