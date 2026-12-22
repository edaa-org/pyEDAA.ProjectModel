# ==================================================================================================================== #
#               _____ ____    _        _      ____            _           _   __  __           _      _                #
#   _ __  _   _| ____|  _ \  / \      / \    |  _ \ _ __ ___ (_) ___  ___| |_|  \/  | ___   __| | ___| |               #
#  | '_ \| | | |  _| | | | |/ _ \    / _ \   | |_) | '__/ _ \| |/ _ \/ __| __| |\/| |/ _ \ / _` |/ _ \ |               #
#  | |_) | |_| | |___| |_| / ___ \  / ___ \ _|  __/| | | (_) | |  __/ (__| |_| |  | | (_) | (_| |  __/ |               #
#  | .__/ \__, |_____|____/_/   \_\/_/   \_(_)_|   |_|  \___// |\___|\___|\__|_|  |_|\___/ \__,_|\___|_|               #
#  |_|    |___/                                            |__/                                                        #
# ==================================================================================================================== #
# Authors:                                                                                                             #
#   Patrick Lehmann                                                                                                    #
#                                                                                                                      #
# License:                                                                                                             #
# ==================================================================================================================== #
# Copyright 2021-2026 Electronic Design Automation Abstraction (EDA²)                                                  #
# Copyright 2017-2020 Patrick Lehmann - Boetzingen, Germany                                                            #
#                                                                                                                      #
# Licensed under the Apache License, Version 2.0 (the "License");                                                      #
# you may not use this file except in compliance with the License.                                                     #
# You may obtain a copy of the License at                                                                              #
#                                                                                                                      #
#   http://www.apache.org/licenses/LICENSE-2.0                                                                         #
#                                                                                                                      #
# Unless required by applicable law or agreed to in writing, software                                                  #
# distributed under the License is distributed on an "AS IS" BASIS,                                                    #
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.                                             #
# See the License for the specific language governing permissions and                                                  #
# limitations under the License.                                                                                       #
#                                                                                                                      #
# SPDX-License-Identifier: Apache-2.0                                                                                  #
# ==================================================================================================================== #
#
"""Instantiation tests for the project model."""
from pathlib                        import Path

from pyTooling.Testing              import Testcase

from pySVModel                      import SystemVerilogVersion
from pyVHDLModel                    import VHDLVersion

from pyEDAA.ProjectModel            import Design, FileSet, File, FileTypes, TextFile, Project, VHDLLibrary, Attribute
from pyEDAA.ProjectModel.Attributes import KeyValueAttribute


if __name__ == "__main__": # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unitest <testcase module>'")
	exit(1)


class Instantiate(Testcase):
	def test_FileSet(self) -> None:
		fileset = FileSet("fileset")

		self.assertIsNotNone(fileset)
		self.assertEqual("fileset", fileset.Name)
		self.assertEqual(Path("."), fileset.Directory)
		self.assertIsNone(fileset.Design)
		self.assertEqual(0, len(fileset._files))

	def test_WithDesign(self) -> None:
		design =  Design("design")
		filesetName = "fileset"
		fileset = FileSet(filesetName, design=design)

		self.assertIsNotNone(fileset)
		self.assertEqual(filesetName, fileset.Name)
		self.assertIs(design, fileset.Design)
		self.assertIs(design, fileset.Parent)
		self.assertIs(fileset, design.FileSets[filesetName])
		self.assertEqual(0, len(fileset._files))

	def test_WithDesignDuplicateName(self) -> None:
		design = Project("project").DefaultDesign
		default = design.DefaultFileSet

		with self.assertRaisesRegex(Exception, "already contains a fileset named 'default'"):
			FileSet("default", design=design)

		self.assertIs(default, design.FileSets["default"])
		self.assertIs(default, design.DefaultFileSet)
		self.assertIs(design, default.Parent)

	def test_WithDesignAndParent(self) -> None:
		project = Project("project")
		design = Design("other", project=project)
		parent = design.DefaultFileSet
		child = FileSet("child", design=design, parent=parent)

		self.assertIs(child, parent.FileSets["child"])
		self.assertIs(parent, child.Parent)
		self.assertIs(design, child.Design)
		self.assertIs(project, child.Project)
		self.assertNotIn("child", design.FileSets)
		self.assertNotIn("child", project.DefaultDesign.FileSets)

	def test_WithProject(self) -> None:
		project = Project("project")
		fileset = FileSet("fileset", project=project)

		self.assertIs(project, fileset.Project)
		self.assertIs(project.DefaultDesign, fileset.Design)
		self.assertIs(project.DefaultDesign, fileset.Parent)
		self.assertIs(fileset, project.DefaultDesign.FileSets["fileset"])

	def test_WithProjectDuplicateName(self) -> None:
		project = Project("project")
		design = project.DefaultDesign
		default = design.DefaultFileSet

		with self.assertRaisesRegex(Exception, "already contains a fileset named 'default'"):
			FileSet("default", project=project)

		self.assertIs(default, design.FileSets["default"])
		self.assertIs(default, design.DefaultFileSet)

	def test_WithVHDLLibrary(self) -> None:
		vhdlLibrary = VHDLLibrary("library")
		fileset = FileSet("fileset", vhdlLibrary=vhdlLibrary)

		self.assertIs(vhdlLibrary, fileset.VHDLLibrary)

	def test_WithVersions(self) -> None:
		vhdlVersion = VHDLVersion.VHDL2019
		verilogVersion = SystemVerilogVersion.Verilog2005
		svVersion = SystemVerilogVersion.SystemVerilog2017

		fileset = FileSet("fileset", vhdlVersion=vhdlVersion, verilogVersion=verilogVersion, svVersion=svVersion)

		self.assertEqual(vhdlVersion, fileset.VHDLVersion)
		self.assertEqual(verilogVersion, fileset.VerilogVersion)
		self.assertEqual(svVersion, fileset.SVVersion)


class Operations(Testcase):
	def test_AddFile_WrongType(self) -> None:
		fileSet = FileSet("fileset")

		with self.assertRaises(TypeError):
			fileSet.AddFile("file_A.txt")

	def test_AddFile_Normal(self) -> None:
		file = File(Path("file_A.txt"))
		fileSet = FileSet("fileset")
		fileSet.AddFile(file)

		self.assertIn(file, list(fileSet.Files()))

	def test_AddFile_Again(self) -> None:
		file = File(Path("file_A.txt"))
		fileSet = FileSet("fileset")
		fileSet.AddFile(file)

		self.assertIn(file, list(fileSet.Files()))

		with self.assertRaises(ValueError):
			fileSet.AddFile(file)

	def test_AddFile_Used(self) -> None:
		file = File(Path("file_A.txt"))
		fileSet_1 = FileSet("fileset_1")
		fileSet_2 = FileSet("fileset_2")
		fileSet_1.AddFile(file)

		with self.assertRaises(ValueError):
			fileSet_2.AddFile(file)

	def test_AddFiles(self) -> None:
		file = File(Path("file_A.txt"))
		files = (file, )
		fileSet = FileSet("fileset")
		fileSet.AddFiles(files)

		self.assertIn(file, list(fileSet.Files()))

	def test_AddFileSet(self) -> None:
		subFileSet = FileSet("subfileset")
		fileset = FileSet("fileset")
		fileset.AddFileSet(subFileSet)

		self.assertEqual(1, len(fileset.FileSets))
		self.assertIn("subfileset", fileset.FileSets)
		self.assertEqual(subFileSet, fileset.FileSets["subfileset"])

		with self.assertRaisesRegex(Exception, "cannot contain itself"):
			subFileSet.AddFileSet(fileset)
		self.assertIsNone(fileset.Parent)

	def test_RejectSecondParent(self) -> None:
		project = Project("project")
		design = project.DefaultDesign
		parent = design.DefaultFileSet
		child = FileSet("child", project=project)
		file = File(Path("child.v"))
		child.AddFile(file)

		with self.assertRaisesRegex(Exception, "parent"):
			parent.AddFileSet(child)
		with self.assertRaisesRegex(Exception, "parent"):
			child.Parent = parent

		self.assertIs(design, child.Parent)
		self.assertNotIn("child", parent.FileSets)
		self.assertEqual(2, design.TotalFileSetCount)
		self.assertListEqual([file], list(design.Files()))

	def test_RejectSecondDesign(self) -> None:
		project = Project("project")
		design = project.DefaultDesign
		other = Design("other", project=project)
		fileset = FileSet("sources")
		fileset.Project = project

		with self.assertRaisesRegex(Exception, "parent"):
			other.AddFileSet(fileset)
		with self.assertRaisesRegex(Exception, "another design"):
			fileset.Design = other

		self.assertIs(design, fileset.Design)
		self.assertIs(design, fileset.Parent)
		self.assertIs(fileset, design.FileSets["sources"])
		self.assertNotIn("sources", other.FileSets)

	def test_RejectMismatchedProject(self) -> None:
		project = Project("project")
		other = Project("other").DefaultDesign

		with self.assertRaisesRegex(Exception, "project"):
			FileSet("sources", project=project, design=other)

		self.assertNotIn("sources", project.DefaultDesign.FileSets)
		self.assertNotIn("sources", other.FileSets)

		fileset = FileSet("sources")
		fileset.Design = project.DefaultDesign
		with self.assertRaisesRegex(Exception, "project"):
			other.AddFileSet(fileset)

		self.assertIs(project, fileset.Project)
		self.assertIs(project.DefaultDesign, fileset.Design)
		self.assertNotIn("sources", other.FileSets)

	def test_AddFileSets(self) -> None:
		subFileSet = FileSet("subfileset")
		subFileSets = (subFileSet, )
		fileset = FileSet("fileset")
		fileset.AddFileSets(subFileSets)

		self.assertEqual(1, len(fileset.FileSets))
		self.assertIn("subfileset", fileset.FileSets)
		self.assertEqual(subFileSet, fileset.FileSets["subfileset"])


class Properties(Testcase):
	def test_SetParentToFileSet(self) -> None:
		fileSet = FileSet("fileset")
		subFileSet = FileSet("subfileset")

		subFileSet.Parent = fileSet

		self.assertIn("subfileset", fileSet.FileSets)
		self.assertIs(subFileSet, fileSet.FileSets["subfileset"])

	def test_SetParentToDesign(self) -> None:
		design = Design("design")
		fileSet = FileSet("fileset")

		fileSet.Parent = design

		self.assertIn("fileset", design.FileSets)
		self.assertIs(fileSet, design.FileSets["fileset"])

	def test_SetDirectoryLater(self) -> None:
		path = Path("fileset")
		fileset = FileSet("fileset")

		fileset.Directory = path

		self.assertIs(path, fileset.Directory)

	def test_ResolveDirectory(self) -> None:
		projectDirectoryPath = Path.cwd() / "project"
		designDirectory = "designA"
		filesetDirectoy = "fileset"

		project = Project("project", projectDirectoryPath)
		design = Design("design", directory=Path(designDirectory), project=project)
		fileset = FileSet("fileset", directory=Path(filesetDirectoy), design=design)

		self.assertEqual(f"{projectDirectoryPath.as_posix()}/{designDirectory}/{filesetDirectoy}", fileset.ResolvedPath.as_posix())

	def test_SetProjectLater(self) -> None:
		project = Project("project")
		fileset = FileSet("fileset")

		fileset.Project = project

		self.assertIs(project, fileset.Project)
		self.assertIs(project.DefaultDesign, fileset.Design)
		self.assertIs(project.DefaultDesign, fileset.Parent)
		self.assertIs(fileset, project.DefaultDesign.FileSets["fileset"])

	def test_SetProjectWithChildren(self) -> None:
		project = Project("project")
		parent = FileSet("parent")
		child = FileSet("child", parent=parent)
		parent.Project = project

		self.assertIs(project, child.Project)
		self.assertIs(project.DefaultDesign, child.Design)
		self.assertIs(parent, child.Parent)
		self.assertNotIn("child", project.DefaultDesign.FileSets)
		project.Validate()

	def test_RejectProjectConflictingWithChild(self) -> None:
		project = Project("project")
		other = Project("other")
		parent = FileSet("parent")
		child = FileSet("child", parent=parent, project=other)

		with self.assertRaisesRegex(Exception, "project"):
			parent.Project = project

		self.assertIsNone(parent.Project)
		self.assertIsNone(parent.Design)
		self.assertIsNone(parent.Parent)
		self.assertNotIn("parent", project.DefaultDesign.FileSets)
		self.assertIs(other, child.Project)
		self.assertIs(parent, child.Parent)

	def test_SetProjectDuplicateName(self) -> None:
		project = Project("project")
		design = project.DefaultDesign
		sources = FileSet("sources", project=project)
		duplicate = FileSet("sources")

		with self.assertRaisesRegex(Exception, "already contains a fileset named 'sources'"):
			duplicate.Project = project

		self.assertIs(sources, design.FileSets["sources"])
		self.assertIsNone(duplicate.Project)
		self.assertIsNone(duplicate.Design)
		self.assertIsNone(duplicate.Parent)

	def test_SetDifferentProject(self) -> None:
		project = Project("project")
		otherProject = Project("other")
		fileset = FileSet("fileset", project=project)

		with self.assertRaisesRegex(Exception, "project"):
			fileset.Project = otherProject
		self.assertIs(project, fileset.Project)
		self.assertIs(fileset, project.DefaultDesign.FileSets["fileset"])
		self.assertNotIn("fileset", otherProject.DefaultDesign.FileSets)

	def test_SetDesignLater(self) -> None:
		design =  Design("design")
		fileset = FileSet("fileset")

		fileset.Design = design

		self.assertIs(design, fileset.Design)

	def test_SetDesignWithProjectLater(self) -> None:
		project = Project("project")
		design =  Design("design", project=project)
		fileset = FileSet("fileset")

		fileset.Design = design

		self.assertIs(project, fileset.Project)
		self.assertIs(design, fileset.Design)

	def test_SetVHDLLibrary(self) -> None:
		vhdlLibrary = VHDLLibrary("library")
		fileset = FileSet("fileset")

		fileset.VHDLLibrary = vhdlLibrary

		self.assertIs(vhdlLibrary, fileset.VHDLLibrary)

	def test_GetVHDLLibraryFromParentFileSet(self) -> None:
		vhdlLibrary = VHDLLibrary("library")
		parent = FileSet("parent", vhdlLibrary=vhdlLibrary)
		fileset = FileSet("fileset", parent=parent)

		self.assertEqual(vhdlLibrary, fileset.VHDLLibrary)

	def test_SetVersionsLater(self) -> None:
		fileset = FileSet("fileset")

		vhdlVersion = VHDLVersion.VHDL2019
		verilogVersion = SystemVerilogVersion.Verilog2005
		svVersion = SystemVerilogVersion.SystemVerilog2017

		fileset.VHDLVersion = vhdlVersion
		fileset.VerilogVersion = verilogVersion
		fileset.SVVersion = svVersion

		self.assertEqual(vhdlVersion, fileset.VHDLVersion)
		self.assertEqual(verilogVersion, fileset.VerilogVersion)
		self.assertEqual(svVersion, fileset.SVVersion)

	def test_GetVersionsFromParentFileSet(self) -> None:
		vhdlVersion = VHDLVersion.VHDL2019
		verilogVersion = SystemVerilogVersion.Verilog2005
		svVersion = SystemVerilogVersion.SystemVerilog2017

		parent = FileSet("parent", vhdlVersion=vhdlVersion, verilogVersion=verilogVersion, svVersion=svVersion)
		fileset = FileSet("fileset", parent=parent)

		self.assertEqual(vhdlVersion, fileset.VHDLVersion)
		self.assertEqual(verilogVersion, fileset.VerilogVersion)
		self.assertEqual(svVersion, fileset.SVVersion)

	def test_GetVersionsFromDesign(self) -> None:
		vhdlVersion = VHDLVersion.VHDL2019
		verilogVersion = SystemVerilogVersion.Verilog2005
		svVersion = SystemVerilogVersion.SystemVerilog2017

		design = Design("design", vhdlVersion=vhdlVersion, verilogVersion=verilogVersion, svVersion=svVersion)
		fileset = FileSet("fileset", design=design)

		self.assertEqual(vhdlVersion, fileset.VHDLVersion)
		self.assertEqual(verilogVersion, fileset.VerilogVersion)
		self.assertEqual(svVersion, fileset.SVVersion)


class FileFilter(Testcase):
	_design: Design

	def setUp(self) -> None:
		self._design =   Design("design")
		self._fileset1 = FileSet("fileset1", design=self._design)

		self._file1 =   File(Path("file1.file"))
		self._file2 =   File(Path("file2.file"))
		self._file3 =   File(Path("file3.file"))

		self._fileset1.AddFile(self._file1)
		self._fileset1.AddFiles((self._file2, self._file3))

		self._textfile1 = TextFile(Path("text1.txt"), fileSet=self._fileset1)

		self._fileset2 =  FileSet("fileset2", design=self._design)
		self._textfile2 = TextFile(Path("text2.txt"), fileSet=self._fileset2)
		self._textfile3 = TextFile(Path("text3.txt"), fileSet=self._fileset2)

	def test_AnyFile(self) -> None:
		result = list(self._design.Files(fileType=FileTypes.Any))

		self.assertEqual(6, len(result))
		self.assertListEqual(result, [self._file1, self._file2, self._file3, self._textfile1, self._textfile2, self._textfile3])

	def test_TextFile(self) -> None:
		result1 = list(self._design.Files(fileType=FileTypes.TextFile))

		self.assertEqual(3, len(result1))
		self.assertListEqual(result1, [self._textfile1, self._textfile2, self._textfile3])

		result2 = list(self._design.Files(fileType=FileTypes.TextFile, fileSet="fileset2"))

		self.assertEqual(2, len(result2))
		self.assertListEqual(result2, [self._textfile2, self._textfile3])


class Validate(Testcase):
	def test_FileSet(self) -> None:
		project = Project("project", rootDirectory=Path("tests/project"))
		design = Design("design", directory=Path("designA"), project=project)
		fileSet = FileSet("fileset", design=design)

		fileSet.Validate()


class Attr(Attribute):
	pass


class Attributes(Testcase):
	def test_AddAttribute_WrongType(self) -> None:
		fileSet = FileSet("fileset")

		with self.assertRaises(TypeError):
			fileSet["attr"] = 5

	def test_AddAttribute_Normal(self) -> None:
		fileSet = FileSet("fileset")

		fileSet[Attr] = 5

	def test_GetAttribute_WrongType(self) -> None:
		fileSet = FileSet("fileset")
		fileSet[Attr] = 5

		with self.assertRaises(TypeError):
			_ = fileSet["attr"]

	def test_GetAttribute_Normal(self) -> None:
		fileSet = FileSet("fileset")
		fileSet[Attr] = 5

		_ = fileSet[Attr]

	def test_DelAttribute_WrongType(self) -> None:
		fileSet = FileSet("fileset")
		fileSet[Attr] = 5

		with self.assertRaises(TypeError):
			del fileSet["attr"]

	def test_DelAttribute_Normal(self) -> None:
		fileSet = FileSet("fileset")
		fileSet[Attr] = 5

		del fileSet[Attr]


class AttributeResolution(Testcase):
	def test_AttachedToFileSet(self) -> None:
		project = Project("project", rootDirectory=Path("project"))
		design = Design("design", directory=Path("designA"), project=project)
		fileSet = FileSet("fileset", design=design)

		fileSet[KeyValueAttribute] = KeyValueAttribute()

		attribute = fileSet[KeyValueAttribute]
		attribute["id1"] = "5"

		self.assertEqual("5", attribute["id1"])
		self.assertEqual("5", fileSet[KeyValueAttribute]["id1"])

	def test_AttachedToDesign(self) -> None:
		project = Project("project", rootDirectory=Path("project"))
		design = Design("design", directory=Path("designA"), project=project)
		fileSet = FileSet("fileset", design=design)

		design[KeyValueAttribute] = KeyValueAttribute()

		attribute = design[KeyValueAttribute]
		attribute["id1"] = "15"
		design[KeyValueAttribute]["id2"] = "25"

		self.assertEqual("15", attribute["id1"])
		self.assertEqual("15", design[KeyValueAttribute]["id1"])
		self.assertEqual("15", fileSet[KeyValueAttribute]["id1"])

		self.assertEqual("25", attribute["id2"])
		self.assertEqual("25", design[KeyValueAttribute]["id2"])
		self.assertEqual("25", fileSet[KeyValueAttribute]["id2"])

		fileSet[KeyValueAttribute] = KeyValueAttribute()
		fileSet[KeyValueAttribute]["id1"] = "-5"

		self.assertEqual("15", design[KeyValueAttribute]["id1"])
		self.assertEqual("-5", fileSet[KeyValueAttribute]["id1"])
