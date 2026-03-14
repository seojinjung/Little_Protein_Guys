'''
Chemistry module. Stores chemical properties of atoms and residues, as well as basic properties like colors.
'''

# Map elements to colors for visualization
ELEMENT_COLORS = {
        # (R, G, B) values normalized to [0, 1]
    "H":  (1.00, 1.00, 1.00),   # White
    "C":  (0.50, 0.50, 0.50),   # Light gray
    "N":  (0.19, 0.31, 0.97),   # Blue
    "O":  (1.00, 0.05, 0.05),   # Red
    "S":  (1.00, 0.78, 0.20),   # Yellow
    "P":  (1.00, 0.50, 0.00),   # Orange
    "F":  (0.56, 0.88, 0.31),   # Light green
    "Cl": (0.12, 0.94, 0.12),   # Green
    "Br": (0.65, 0.16, 0.16),   # Dark red-brown
    "I":  (0.58, 0.00, 0.58),   # Purple
    "Fe": (0.88, 0.40, 0.20),   # Orange-brown
    "Mg": (0.13, 0.55, 0.13),   # Dark green
    "Zn": (0.49, 0.50, 0.69),   # Slate gray-blue
    "Ca": (0.24, 1.00, 0.00),   # Bright green
    "Na": (0.67, 0.36, 0.95),   # Violet
    "K":  (0.56, 0.25, 0.83)    # Purple
}

# Covalent radii table for common elements (in angstroms). Info taken from https://chem.libretexts.org/Ancillary_Materials/Reference/Reference_Tables/Atomic_and_Molecular_Properties/A3%3A_Covalent_Radii
# Note: I used the first column of values from the link above because they seem to be more common when I looked around. Anyway, they should be close enough.
COVALENT_RADII = {
    "H": 0.31,
    "C": 0.76,
    "N": 0.71,
    "O": 0.66,
    "S": 1.05,
    "P": 1.07,
    "F": 0.57,
    "Cl": 1.02,
    "Br": 1.20,
    "I": 1.39,
    "Fe": 1.42,
    "Mg": 1.41,
    "Zn": 1.22,
    "Ca": 1.76,
    "Na": 1.66,
    "K": 2.03
}

# Tolerance in angstroms. Added to sum of covalent radii to determine if two atoms are bonded. Could make user-adjustable, but not a priority right now.
TOLERANCE = 0.4 

# Typical valences for elements, heavily simplified. Data from https://en.wikipedia.org/wiki/Valence_(chemistry)#Maximum_valences_of_the_elements
VALENCES = {
    "H": 1,
    "C": 4,
    "N": 5,
    "O": 2,
    "S": 6,
    "P": 5,
    "F": 1,
    "Cl": 1,
    "Br": 1,
    "I": 1,
    "Fe": 2,   # Can vary widely, but we'll use 2 as a common state
    "Mg": 2,
    "Zn": 2,
    "Ca": 2,
    "Na": 1,
    "K": 1
}