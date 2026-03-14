# Little Protein Guys: A simple protein visualization program
A (very) simplified protein visualizer I built in Python.

**Current version**: v1.0

**Tester protein(s)**: ubiquitin (1UBQ), lysozyme (1LYZ), myoglobin (1MBN)

## Features
- File formats supported: PDB, CIF/mmCIF
- Simple GUI: Menu with options to select files to load, change view mode, and open information dialogs. Mouse controls to rotate, zoom, and pan camera.
- Renders molecules in simplified ball-and-stick, spacefill, backbone, line, and ribbon view modes.

## Installation
This is just a personal project and isn't really meant to be distributed software, but if you want to try it out, you're probably best off downloading the executable in the `releases` folder. If you already have Python and the dependencies listed below, you can also clone this repo and run `main.py`.

### Dependencies
- BioPython: PDB parser
- NumPy: Math
- pygfx: 3D renderer
- PySide6: Qt GUI framework

### **DISCLAIMER!**
This code is *not* fully optimized (so probably don't try to load big proteins), lacks many features, and is not 100% chemically accurate. This is because my goal was never to build a polished product for distribution or serious usage; I'm simply dipping my toes into the water and learning some stuff for myself. 

## Ideas for future updates
- Inclusion of water and heteroatoms (draw water and heteroatoms just as a bunch of smaller (pink?) spheres)
- Highlight residues and chains with mouseover
- Visualize bond types for line and ball-and-stick renderers