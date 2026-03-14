''' 
Line renderer. Draw lines for bonds between atoms. To keep it simple, a wireframe style is used where the thickness of the lines is constant regardless
of zoom. 
'''

# External dependencies
import numpy as np
import pygfx as gfx

# Internal dependencies
from renderers.base_renderer import BaseRenderer
from model.chemistry import ELEMENT_COLORS

class LineRenderer(BaseRenderer):
    def __init__(self, scene, protein, render_group):
        super().__init__(scene, protein, render_group)

        # GPU objects
        self.bond_mesh = None

    def draw(self):
        '''Draw lines for all bonds.'''

        # Clear previous visuals
        self.clear()

        # Failsafe: Make sure bonds are computed
        if not self.protein.bonds:
            return

        # Lines and colors for bonds
        positions = []
        colors = []

        for i, j in self.protein.bonds:
            # Lines
            coord_i = self.protein.atoms[i].coord
            coord_j = self.protein.atoms[j].coord
            positions.extend([coord_i, coord_j])

            # Colors in RGBA
            color_i = self.protein.atoms[i].color
            color_j = self.protein.atoms[j].color
            colors.extend([color_i, color_j])

        # Convert into array
        positions = np.array(positions, dtype=np.float32)
        colors = np.array(colors, dtype=np.float32)
        colors = colors[: len(positions)]  # Ensure colors array matches positions array

        # Create line geometry and material
        geometry = gfx.Geometry(positions=positions, colors=colors)
        material = gfx.LineSegmentMaterial(thickness=2.0, color_mode='vertex', aa=False)    # ngl I didn't really notice a difference with anti-aliasing
                                                                                            # on vs. off, but the option is there I guess.

        line_mesh = gfx.Line(geometry, material)

        self.render_group.add(line_mesh)
        self.bond_mesh = line_mesh
        self.objects.append(line_mesh)

    # Might add to highlight sections or something.
    def update(self):
        pass

    def clear(self):
        super().clear()
        self.bond_mesh = None