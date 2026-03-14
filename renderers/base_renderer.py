'''
Abstract renderer for visualizing molecular structures with VisPy. Other viewing modes build off this base class.
'''

# External dependencies
from abc import ABC, abstractmethod

# Renderer class for visualizing the molecule 
class BaseRenderer(ABC):
    def __init__(self, scene, protein, render_group):
        self.scene = scene          # pygfx scene
        self.protein = protein      # Protein object
        self.objects = []           # Store scene objects
        self.render_group = render_group  # Render group for organizing objects

    @abstractmethod
    def draw(self):
        '''Draw the molecule (spheres, lines, ribbons, etc). To be implemented by subclasses.'''
        pass

    @abstractmethod
    def clear(self):
        '''Clear all objects from the scene.'''
        for obj in self.objects:
            self.render_group.remove(obj)
        
        self.objects = []