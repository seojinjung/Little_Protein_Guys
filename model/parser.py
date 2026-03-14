'''
Parser for protein files.
'''

# External dependencies
from Bio.PDB import PDBParser, MMCIFParser

# Internal dependencies
from model.models import Atom, Protein

# Load structure file and return a Protein object
def load_structure(file_path: str) -> Protein:
    # Choose parser based on file extension
    if file_path.endswith('.pdb'):
        parser = PDBParser(QUIET=True)
    elif file_path.endswith('.cif') or file_path.endswith('.mmcif'):
        parser = MMCIFParser(QUIET=True)
    else:
        raise ValueError("Unsupported file format. Please provide a .pdb or .cif file.")

    structure = parser.get_structure('protein', file_path)

    # List of Atom objects
    atoms = []

    # Structure of PDB files: Structure > Model > Chain > Residue > Atom
    for model in structure:
        for chain in model:
            for residue in chain:
                for atom in residue:
                    # For v1, only include standard residues (exclude water and heteroatoms)
                    if residue.get_id()[0] != ' ':  # [0] = `hetfield`
                        continue

                    # Create an Atom object and add it to the list
                    atom_obj = Atom(
                        atom_name = atom.get_name(),
                        element = atom.element if atom.element else atom.get_name()[0],  # Fallback: use first letter of atom name as element
                        x = atom.coord[0],
                        y = atom.coord[1],
                        z = atom.coord[2],
                        residue_name = residue.get_resname(),
                        residue_id = residue.get_id()[1],  # [1] = `resseq`
                        chain_id = chain.get_id()
                    )

                    atoms.append(atom_obj)

    protein = Protein(atoms)
    
    return protein