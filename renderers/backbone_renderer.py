'''
Backbone renderer. For simplicity, only filters for CA atoms.
'''

# External dependencies
import numpy as np
import pygfx as gfx

# Internal dependencies
from renderers.base_renderer import BaseRenderer

COLOR = (0.34, 0.9, 0.34, 1.0) # Bright green; can modify 

class BackboneRenderer(BaseRenderer):
    def __init__(self, scene, protein, render_group):
        super().__init__(scene, protein, render_group)

        # Filter CA atoms
        self.ca_atoms = [atom for atom in self.protein.atoms if atom.atom_name == 'CA']

        # CA trace segments for each chain; list of lists of atoms
        self.segments = self._ca_trace()

        # GPU objects
        self.atom_mesh = None
        self.bond_mesh = None

    def draw(self):
        '''Draw as a series of instanced cylinders.'''

        # Clear previous visuals
        self.clear()

        # Failsafe: Make sure CA trace segments exist
        if not self.segments:
            return

        self._build_backbone()
        self._add_ca_atoms() 

    def _ca_trace(self):
        '''Retrieve CA atoms and create continuous trace.'''

        # Create continuous trace
        segments = []
        current_segment = [self.ca_atoms[0]]

        for prev, curr in zip(self.ca_atoms, self.ca_atoms[1:]):

            same_chain = prev.chain_id == curr.chain_id
            sequential = curr.residue_id == prev.residue_id + 1

            if same_chain and sequential:
                current_segment.append(curr)
            else:
                segments.append(current_segment)
                current_segment = [curr]

        segments.append(current_segment)
        return segments
    
    def _add_ca_atoms(self):
        '''Add CA atoms as spheres. Primarily to smooth out backbone.'''
        # Instance data arrays
        positions = np.array([atom.coord for atom in self.ca_atoms], dtype=np.float32)

        # Geometry
        geometry = gfx.sphere_geometry(radius=0.25, width_segments=12, height_segments=12)

        # Material
        material = gfx.MeshPhongMaterial(color = COLOR)

        # Add instanced mesh to scene
        mesh = gfx.InstancedMesh(geometry, material, len(self.ca_atoms))
        self.render_group.add(mesh)

        # Set matrices
        matrices = np.repeat(np.eye(4)[None, :, :], len(self.ca_atoms), axis=0)
        matrices[:, :3, 3] = positions

        for i in range(len(self.ca_atoms)):
            mesh.set_matrix_at(i, matrices[i])

        # Store reference
        self.atom_mesh = mesh
        self.objects.append(mesh)

    def _build_backbone(self):
        '''Build instanced cylinders for backbone segments.'''
        
        matrices = []
        radius = 0.25

        # Create transformation matrices for each bond segment
        for segment in self.segments:
            for a, b in zip(segment, segment[1:]):
                p1 = a.coord
                p2 = b.coord

                vec = p2 - p1
                length = np.linalg.norm(vec)

                direction = vec / length
                midpoint = (p1 + p2) / 2

                if abs(direction[1]) < 0.99:
                    helper = np.array([0,1,0])
                else:
                    helper = np.array([1,0,0])

                x_axis = np.cross(helper, direction)
                x_axis /= np.linalg.norm(x_axis)

                z_axis = np.cross(direction, x_axis)

                # Build transformation matrix for this bond
                mat = np.eye(4)
                mat[:3,0] = x_axis * radius
                mat[:3,1] = z_axis * radius
                mat[:3,2] = direction * length
                mat[:3,3] = midpoint

                matrices.append(mat)

        # Convert to array
        matrices = np.array(matrices, dtype=np.float32)

        # Create cylinder geometry and material
        geometry = gfx.cylinder_geometry(radius_top=1.0, radius_bottom=1.0, height=1.0, radial_segments=8)
        material = gfx.MeshPhongMaterial(color=COLOR)

        # Instanced mesh
        mesh = gfx.InstancedMesh(geometry, material, len(matrices))
        self.render_group.add(mesh)

        # Set matrices
        for i in range(len(matrices)):
            mesh.set_matrix_at(i, matrices[i])

        # Store references
        self.bond_mesh = mesh
        self.objects.append(mesh)

    # Might add to highlight sections or something.
    def update(self):
        pass

    def clear(self):
        super().clear()
        self.bond_mesh = None