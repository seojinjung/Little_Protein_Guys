'''
Main class for pygfx viewer. Sets up canvas, scene, camera, renderer, and drawing. Passes canvas to GUI.
'''
# External dependencies
import pygfx as gfx

# Internal dependencies
from model.parser import load_structure
from renderers import *

class Viewer:
    def __init__(self, canvas):
        '''Initialize the viewer.'''

        # Set up pygfc canvas, renderer, and scene; can add GUI to this later
        self.canvas = canvas
        self.renderer = gfx.renderers.WgpuRenderer(self.canvas)
        self.scene = gfx.Scene()

        # Add lighting and camera to scene
        self.camera = gfx.PerspectiveCamera(fov=70, aspect=16/9)
        self.camera.local.z = 10    # default camera position
        self.scene.add(gfx.AmbientLight(), self.camera.add(gfx.DirectionalLight())) # Add ambient and directional lighting
        
        # Add controller for mouse interaction
        controller = gfx.OrbitController(self.camera) 
        controller.register_events(self.renderer) # add default mouse controls (rotate, zoom, pan)

        # Initialize empty protein and renderer
        self.protein = None
        self.prot_renderer = None

        # gfx group
        self.render_group = gfx.Group()
        self.scene.add(self.render_group)

        # Initial draw: introduction message
        intro_text = gfx.Text(
            material = gfx.TextMaterial(color=(0.8, 0.8, 0.8, 1.0)),
            text = 'Hello! :)\nImport a protein structure file to get started!',
            font_size = 12,
            text_align = 'center')
        intro_text.local.position = (0, 0, -150)
        self.render_group.add(intro_text)

        self.canvas.request_draw(self.draw)

    def load_protein(self, file_path):
        '''Load a protein from a structure file and add it to the scene.'''
        # Remove previously rendered protein from scene
        self.render_group.clear()  

        self.protein = load_structure(file_path)
        self.camera.show_object(self.protein.compute_bounding_sphere()) # set camera
        
        # default load
        self.prot_renderer = BallAndStickRenderer(self.scene, self.protein, self.render_group)
        self.prot_renderer.draw()

        self.canvas.request_draw(self.draw)

    def draw(self):
        self.renderer.render(self.scene, self.camera)

    def set_renderer(self, renderer_type):
        '''Set the renderer type and redraw the scene.'''
        # Clear previous renderer from scene
        self.render_group.clear() 
        # There's another clear() function in the renderer classes themselves, but I haven't figured out how to make them work.
        # But I'm keeping them in case they become useful for changing something later. lol

        match renderer_type:
            case 'line':
                self.prot_renderer = LineRenderer(self.scene, self.protein, self.render_group)
            case 'ball_and_stick':
                self.prot_renderer = BallAndStickRenderer(self.scene, self.protein, self.render_group)
            case 'spacefill':
                self.prot_renderer = SpacefillRenderer(self.scene, self.protein, self.render_group)
            case 'backbone':
                self.prot_renderer = BackboneRenderer(self.scene, self.protein, self.render_group)
            case 'ribbon':
                self.prot_renderer = RibbonRenderer(self.scene, self.protein, self.render_group)
        
        # Redraw scene with new renderer
        self.prot_renderer.draw()
        self.canvas.request_draw(self.draw)