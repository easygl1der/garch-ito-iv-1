# -*- coding: utf-8 -*-
import numpy as np
import matplotlib.pyplot as plt

def generate_high_frequency_data(X, noise_level=10**(-6)):
    """
    Perturb the input log price process X to generate high-frequency data Y
    
    Parameters:
    X: Input log price process (natural logarithm of price)
    noise_level: Noise level, default is 10^(-6)
    
    Returns:
    Y: Perturbed data, where Y = X + ε, ε ~ N(0, noise_level)
    """
    # Generate noise terms with the same length as X
    epsilon = np.random.normal(0, noise_level, size=len(X))
    
    # Generate perturbed data Y
    Y = X + epsilon
    
    return Y

# Test function
if __name__ == "__main__":
    # Create test data
    np.random.seed(42)  # Set random seed to ensure reproducible results
    
    # Original prices
    prices = np.array([4953.79, 4890.24, 4873.64, 4853.32, 4895.18])
    
    # Convert to log prices
    X = np.log(prices)
    
    # Generate perturbed data
    Y = generate_high_frequency_data(X)
    
    # Print results
    print(f"Original prices: {prices}")
    print(f"Log prices X: {X}")
    print(f"Perturbed log prices Y: {Y}")
    print(f"Perturbation (Y-X): {Y-X}")
    
    # Visualize results
    plt.figure(figsize=(12, 6))
    
    # Plot original log price data
    plt.plot(X, 'r-o', label='Log price X')
    
    # Plot perturbed log price data
    plt.plot(Y, 'b-x', alpha=0.7, label='Perturbed log price Y')
    
    plt.title('Log Price Perturbation Test')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()