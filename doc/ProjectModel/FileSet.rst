.. _projectmodel-fileset:

FileSet
#######

Generic description of an EDA file set (group of files).

Creating a top-level file set with a project registers it in the project's default design. You can select a registered
file set as the default by object or by name.

.. code-block:: python

   from pyEDAA.ProjectModel import FileSet, Project

   project = Project("example")
   sources = FileSet("sources", project=project)
   project.DefaultDesign.DefaultFileSet = sources

Assigning ``Project`` to a standalone file set later has the same effect. To choose a specific design, pass ``design=``
when creating the file set or call ``design.AddFileSet`` with a standalone file set. All these forms use
``Design.AddFileSet``, which sets the parent and rejects duplicate names. Every new design already has a file set named
``default``. Use ``design.FileSets["default"]`` to access it.

A file set can have only one parent. To nest a file set, pass ``parent=`` when creating it or add a standalone file set
to its parent. Nested file sets appear in their parent's ``FileSets`` dictionary. Only top-level file sets can serve as
a design's default.


.. rubric:: Class Relationship

.. mermaid::

   graph TD;
     Project --> Design;
     Design  --> VHDLLibrary;
     Design  --> FileSet;
     VHDLLibrary --> File;
     FileSet --> File

     style FileSet fill:#ee9b00


Condensed definition of class :class:`~pyEDAA.ProjectModel.FileSet`
===================================================================

.. code-block:: Python

   @export
   class FileSet:
     _name:        str
     _project:     Nullable['Project']
     _design:      Nullable['Design']
     _directory:   Nullable[Path]
     _parent:      Nullable[Union['FileSet', 'Design']]
     _fileSets:    Dict[str, 'FileSet']
     _files:       List[File]

     _vhdlLibrary:     'VHDLLibrary'
     _vhdlVersion:     VHDLVersion
     _verilogVersion:  VerilogVersion
     _svVersion:       SystemVerilogVersion

     def __init__(
       self,
       name: str,
       directory: Path = Path("."),
       project: 'Project' = None,
       design: 'Design' = None,
       parent: Nullable['FileSet'] = None,
       vhdlLibrary: Union[str, 'VHDLLibrary'] = None,
       vhdlVersion: VHDLVersion = None,
       verilogVersion: VerilogVersion = None,
       svVersion: SystemVerilogVersion = None
     ):

     @property
     def Name(self) -> str:

     @property
     def Project(self) -> Nullable['Project']:
     @Project.setter
     def Project(self, value: 'Project') -> None:

     @property
     def Design(self) -> Nullable['Design']:
     @Design.setter
     def Design(self, value: 'Design') -> None:

     @property
     def Directory(self) -> Path:
     @Directory.setter
     def Directory(self, value: Path) -> None:

     @property
     def ResolvedPath(self) -> Path:

     @property
     def Parent(self) -> Nullable[Union['FileSet', 'Design']]:
     @Parent.setter
     def Parent(self, value: Union['FileSet', 'Design']) -> None:

     @property
     def FileSets(self) -> Dict[str, 'FileSet']:

     def Files(self, fileType: FileType = FileTypes.Any, fileSet: Union[str, 'FileSet'] = None) -> Generator[File, None, None]:

     def AddFile(self, file: File) -> None:

     def AddFiles(self, files: Iterable[File]) -> None:

     @property
     def VHDLLibrary(self) -> 'VHDLLibrary':
     @VHDLLibrary.setter
     def VHDLLibrary(self, value: 'VHDLLibrary') -> None:

     @property
     def VHDLVersion(self) -> VHDLVersion:
     @VHDLVersion.setter
     def VHDLVersion(self, value: VHDLVersion) -> None:

     @property
     def VerilogVersion(self) -> VerilogVersion:
     @VerilogVersion.setter
     def VerilogVersion(self, value: VerilogVersion) -> None:

     @property
     def SVVersion(self) -> SystemVerilogVersion:
     @SVVersion.setter
     def SVVersion(self, value: SystemVerilogVersion) -> None:
