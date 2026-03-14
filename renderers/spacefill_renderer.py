'''
Spacefill renderer. Not really accurate to any real world measurements; just shows atoms as big spheres.
'''

# External dependencies
import numpy as np
import pygfx as gfx

# Internal dependencies
from renderers.base_renderer import BaseRenderer

class SpacefillRenderer(BaseRenderer):
    def __init__(self, scene, protein, render_group):
        super().__init__(scene, protein, render_group)

        # GPU objects
        self.atom_mesh = None

    def draw(self):
        '''Draw atoms.'''
        self.clear()  # Always start by clearing previous objects

        if not self.protein.atoms:
            return  # Nothing to draw
        
        self._build_atoms()

    def _build_atoms(self):
        '''Draw atoms as slightly oversized spheres.'''
        
        atoms = self.protein.atoms
        n = len(atoms) 

        # Instance data arrays
        positions = np.zeros((n, 3), dtype=np.float32)
        colors = np.zeros((n, 3), dtype=np.float32)

        for i, atom in enumerate(atoms):
            positions[i] = atom.coord
            colors[i] = atom.color

        # Make instances meshes for each color (element) to optimize rendering
        unique_colors = np.unique(colors, axis=0) 

        for color in unique_colors:
            # Find atoms with this color
            mask = np.all(colors == color, axis=1)
            color_positions = positions[mask]
            count = len(color_positions)

            # Geometry
            geometry = gfx.sphere_geometry(radius=1.5, width_segments=12, height_segments=12)

            # Material
            material = gfx.MeshPhongMaterial(color = color)

            # Add instanced mesh to scene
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
    
    # Might add to highlight sections or something.
    def update(self):
        pass

    def clear(self):
        super().clear()
        self.atom_mesh = None