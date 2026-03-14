''' 
Ball-and-stick renderer. 
'''

# External dependencies
import numpy as np
import pygfx as gfx

# Internal dependencies
from renderers.base_renderer import BaseRenderer

class BallAndStickRenderer(BaseRenderer):
    def __init__(self, scene, protein, render_group, bond_radius=0.5):
        super().__init__(scene, protein, render_group)

        self.bond_radius = bond_radius

        # GPU objects
        self.atom_mesh = None
        self.bond_mesh = None

    def draw(self):
        '''Draw atoms and bonds.'''
        self.clear()  # Always start by clearing previous objects

        if not self.protein.atoms or not self.protein.bonds:
            return  # Nothing to draw
        
        self._build_atoms()
        self._build_bonds()

    def _build_atoms(self):
        '''Build instanced spheres for atoms.'''
        atoms = self.protein.atoms
        n = len(atoms) 

        # Instance data arrays
        positions = np.zeros((n, 3), dtype=np.float32)
        colors = np.zeros((n, 3), dtype=np.float32)

        for i, atom in enumerate(atoms):
            positions[i] = atom.coord
            colors[i] = atom.color

        # Make instanced meshes for each color (element) to optimize rendering
        unique_colors = np.unique(colors, axis=0) 

        for color in unique_colors:
            # Find atoms with this color
            mask = np.all(colors == color, axis=1)
            color_positions = positions[mask]
            count = len(color_positions)

            # Geometry
            geometry = gfx.sphere_geometry(radius=0.50, width_segments=12, height_segments=12)

            # Material
            material = gfx.MeshPhongMaterial(color = color)

            # Add instanced mesh to scene group
            mesh = gfx.InstancedMesh(geometry, material, count)
            self.render_group.add(mesh)

            # Set matrices
            matrices = np.repeat(np.eye(4)[None, :, :], count, axis=0)
            matrices[:, :3, 3] = color_positions

            for i in range(count):
                mesh.set_matrix_at(i, matrices[i])

        # Store reference
        self.atom_mesh = mesh
        self.objects.append(mesh)
        
    def _build_bonds(self):
        '''Build instanced cylinders for bonds.'''
        bonds = self.protein.bonds
        atoms = self.protein.atoms

        if not bonds:
            return  # No bonds to draw

        # Attribute arrays for each bond
        positions = []
        directions = []
        lengths = []
        colors = []

        # Grab attributes from each bond half; done this way to color each half by adjacent element
        for a, b in bonds:
            atom_a = atoms[a]
            atom_b = atoms[b]

            start = atom_a.coord
            end = atom_b.coord

            vec = end - start
            length = np.linalg.norm(vec)

            direction = vec / length
            midpoint = (start + end) / 2

            half_length = length / 2

            # First half (atom A -> midpoint)
            positions.append((start + midpoint) / 2)
            directions.append(direction)
            lengths.append(half_length)
            colors.append(atom_a.color)

            # Second half (midpoint -> atom B)
            positions.append((midpoint + end) / 2)
            directions.append(direction)
            lengths.append(half_length)
            colors.append(atom_b.color)

        # Convert all to np arrays
        positions = np.array(positions, dtype=np.float32)
        directions = np.array(directions, dtype=np.float32)
        lengths = np.array(lengths, dtype=np.float32)
        colors = np.array(colors, dtype=np.float32)

        # Group by unique colors
        unique_colors = np.unique(colors, axis=0)

        for color in unique_colors:
            mask = np.all(colors == color, axis=1)
            
            positions_subset = positions[mask]
            directions_subset = directions[mask]
            lengths_subset = lengths[mask]
            
            count = len(positions_subset)   # For transformation matrices

            # Geometry
            geometry = gfx.cylinder_geometry(
                radius_bottom=self.bond_radius,
                radius_top=self.bond_radius,
                height=1.0, 
                radial_segments=8)    
            
            # Material
            material = gfx.MeshPhongMaterial(color=color)

            # Instanced mesh
            mesh = gfx.InstancedMesh(geometry, material, count)
            self.render_group.add(mesh)

            # Build transformation matrices for each bond half
            for i in range(count):
                direction = directions_subset[i]
                length = lengths_subset[i]
                position = positions_subset[i]

                # Pick helper vector for constructing orthonormal basis that's not parallel to the bond direction
                if abs(direction[1]) < 0.99:
                    helper = np.array([0,1,0])
                else:   
                    helper = np.array([1,0,0])
                
                x_axis = np.cross(helper, direction)
                x_axis /= np.linalg.norm(x_axis)

                z_axis = np.cross(direction, x_axis)

                # Build transformation matrix for this bond
                mat = np.eye(4)
                mat[:3,0] = x_axis * self.bond_radius
                mat[:3,1] = z_axis * self.bond_radius
                mat[:3,2] = direction * length
                mat[:3,3] = position

                mesh.set_matrix_at(i, mat)

        # Add to scene and store reference
        self.bond_mesh = mesh
        self.objects.append(mesh)
    
    # Might add to highlight sections or something.
    def update(self):
        pass

    def clear(self):
        super().clear()
        self.atom_mesh = None
        self.bond_mesh = None