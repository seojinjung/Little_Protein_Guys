'''
Ribbon renderer.
'''

# External dependencies
import numpy as np
import pygfx as gfx

# Internal dependencies
from renderers.base_renderer import BaseRenderer

COLOR = (0.34, 0.9, 0.34, 1.0) # Bright green; can modify 

class RibbonRenderer(BaseRenderer):
    def __init__(self, scene, protein, render_group):
        super().__init__(scene, protein, render_group)

        self.chains = self._backbone_triplets() # Dictionary mapping chain IDs to lists of (N, CA, C) coordinate triplets

        # GPU objects
        self.ribbon_mesh = None

    def draw(self):
        '''Draw ribbon representation of the protein.'''

        # Clear previous visuals
        self.clear()

        # Failsafe: Make sure chains exist
        if not self.chains:
            return

        for chain_id, residues in self.chains.items():
            if len(residues) < 4:
                continue  # Need at least 4 residues to draw a ribbon segment

            # Peptide frame orientation 
            frames = self._compute_peptide_frames(residues)

            centers, normals = self._build_spline(frames)
            
            vertices, indices = self._build_ribbon_mesh(centers, normals)

            # Create geometry and material
            geometry = gfx.Geometry(positions = vertices, indices = indices)
            material = gfx.MeshPhongMaterial(color = COLOR, side = 'both')

            # Create mesh and add to scene
            mesh = gfx.Mesh(geometry, material)
            self.render_group.add(mesh)

            # Store references
            self.ribbon_mesh = mesh
            self.objects.append(mesh)

    def _build_ribbon_mesh(self, centers, normals, width = 0.5):
        '''Build ribbon mesh vertices and indices from spline centers and normals.'''

        vertices = []
        indices = []

        for c, n in zip(centers, normals):
            # Compute two vertices for each center point, offset by the normal vector
            vec1 = c + n * width / 2
            vec2 = c - n * width / 2

            vertices.append(vec1)
            vertices.append(vec2)

        vertices = np.array(vertices, dtype=np.float32)

        for i in range(len(centers) - 1):
            l0 = i * 2
            r0 = i * 2 + 1
            l1 = (i + 1) * 2
            r1 = (i + 1) * 2 + 1

            indices.append((l0, r0, l1))
            indices.append((r0, r1, l1))

        indices = np.array(indices, dtype=np.uint32)

        return vertices, indices

    def _build_spline(self, frames, samples = 8):
        '''Build Catmull-Rom spline through CA atoms and compute corresponding normals.'''

        centers = []
        normals = []

        for i in range(1, len(frames) - 2):
            p0 = frames[i-1]['center']
            p1 = frames[i]['center']
            p2 = frames[i+1]['center']
            p3 = frames[i+2]['center']

            n0 = frames[i-1]['normal']
            n1 = frames[i]['normal']
            n2 = frames[i+1]['normal']
            n3 = frames[i+2]['normal']

            # Catmull-Rom spline formula 
            for t in np.linspace(0, 1, samples):
                c = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2*p0 - 5*p1 + 4*p2 - p3) * t**2 + (-p0 + 3*p1 - 3*p2 + p3) * t**3)
                n = 0.5 * ((2 * n1) + (-n0 + n2) * t + (2*n0 - 5*n1 + 4*n2 - n3) * t**2 + (-n0 + 3*n1 - 3*n2 + n3) * t**3)
                
                n /= np.linalg.norm(n) # Normalize normal vector
                
                centers.append(c)
                normals.append(n)
        
        return np.array(centers), np.array(normals)

    def _compute_peptide_frames(self, residues):
        '''Compute peptide frames for each residue based on N, CA, C coordinates.'''

        frames = []

        for n, ca, c in residues:
            vec1 = n - ca
            vec2 = c - ca

            # Cross product -> peptide plane normal
            normal = np.cross(vec1, vec2)
            normal /= np.linalg.norm(normal)

            frames.append({
                'center': ca,
                'normal': normal
            })

        return frames

    def _backbone_triplets(self):
        '''Generate triplets of N - CA - C atoms for each residue to build ribbon segments.'''

        current = {}

        # Filter N, CA, C atoms and group by residue + chain
        for atom in self.protein.atoms:
            if atom.atom_name in ("N", "CA", "C"):
                key = (atom.chain_id, atom.residue_id) # Group by chain and residue
                current.setdefault(key, {})[atom.atom_name] = atom.coord # Only need coordinates for ribbon

        chains = {}

        for key in sorted(current):
            residue = current[key]

            # If all three backbone atoms are present, add to chains dict
            if {"N","CA","C"} <= residue.keys():
                chains.setdefault(atom.chain_id, []).append((residue["N"], residue["CA"], residue["C"]))

        return chains

    def update(self):
        pass

    def clear(self):
        super().clear()
        self.ribbon_mesh = None