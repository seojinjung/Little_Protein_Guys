'''
Classes for representing protein structures.
'''

# External dependencies
import numpy as np
from typing import List
from scipy.spatial import KDTree 

# Internal dependencies
from model.chemistry import COVALENT_RADII, ELEMENT_COLORS, TOLERANCE, VALENCES

# Atom class represents an atom in a protein structure
class Atom:
    def __init__(self, atom_name, element, x, y, z, residue_name, residue_id, chain_id):
        self.atom_name = atom_name          # Name of the atom (e.g., "CA" for alpha carbon).
        self.element = element              # Chemical element of the atom (e.g., "C" for carbon). 
        self.coord = np.array([x, y, z], dtype=float) # X, Y, and Z coordinates of the atom in 3D space
        self.residue_name = residue_name    # Name of the residue this atom belongs to (e.g., "ALA" for alanine). 
        self.residue_id = residue_id        # Identifier for the chain this atom belongs to (e.g., "A" for chain A). 
        self.chain_id = chain_id            # Identifier for the residue this atom belongs to (e.g., 1 for the first residue).
        self.radius = COVALENT_RADII.get(element, 0.7)  # Covalent radius for bonding calculations; default to 0.7 if element not found
        self.color = np.array(ELEMENT_COLORS.get(element, (0.0, 1.0, 0.0)), dtype=float)  # Color for visualization; default to green if element not found

# Protein class represents a protein structure (atoms and bonds)
class Protein:
    def __init__(self, atoms: List[Atom], bonds = None):
        self.atoms = atoms
        self.bonds = bonds if bonds is not None else []

        # Compute bonds if not provided
        if not self.bonds:
            self.compute_bonds()

        self.bounding_sphere = self.compute_bounding_sphere()

    # TODO: Use mmCIF bond tables if available
    def compute_bonds(self):
        '''Compute bonds based on covalent radii, valences, and tolerance.'''
        positions = np.array([atom.coord for atom in self.atoms])
        tree = KDTree(positions)

        # Find all pairs within max possible bonding distance
        max_bond_distance = max(COVALENT_RADII.values()) * 2 + TOLERANCE
        candidate_pairs = list(tree.query_pairs(r=max_bond_distance))

        # Compute distances for all candidate pairs so we can preferentially check closer pairs first
        pair_distances = []
        for i, j in candidate_pairs:
            distance = np.linalg.norm(positions[i] - positions[j])
            pair_distances.append((distance, i, j))
        pair_distances.sort()  # Sort by distance (closest pairs first)

        # Running list of bonds and bond counts for valence checking
        bonds = []
        bond_counts = {i: 0 for i in range(len(self.atoms))}

        for distance, i, j in pair_distances:
            atom1 = self.atoms[i]
            atom2 = self.atoms[j]

            # Distance cutoff for bonding
            max_distance = atom1.radius + atom2.radius + TOLERANCE

            # Check if within bonding distance based on covalent radii and tolerance
            if distance > max_distance:
                continue

            # Valence check
            if bond_counts[i] >= VALENCES.get(atom1.element, 4) or bond_counts[j] >= VALENCES.get(atom2.element, 4):
                continue

            # If bond checks pass, add bond and update counts
            bonds.append((i, j))
            bond_counts[i] += 1
            bond_counts[j] += 1

        self.bonds = bonds

    def compute_bounding_sphere(self):
        '''Compute bounding sphere and center of the protein.'''
       
        # Retrieve coordinates of all atoms
        coords = np.array([atom.coord for atom in self.atoms])

        # Compute center
        center = np.mean(coords, axis=0)

        # Compute radius
        distances = np.linalg.norm(coords - center, axis=1)
        radius = np.max(distances) + 1 # Add some padding

        # Return sphere
        return (*center, radius)