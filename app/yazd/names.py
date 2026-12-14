from enum import Enum


class Field(str, Enum):
    TYPE_FA = "_field_Type_Fa"
    TYPE_EN = "_field_Type_En"
    ICON_UNIVERSITY = "_field_Icon_University"
    UNIVERSITY_FA = "_field_University_Fa"
    BRANCH_FA = "_field_Branch_Fa"
    DEPARTMENT_FA = "_field_Department_Fa"
    GROUP_FA = "_field_Group_Fa"
    FIELD_OF_STUDY_FA = "_field_FieldOfStudy_Fa"
    AREA_OF_STUDY_FA = "_field_AreaOfStudy_Fa"
    TITLE_FA = "_field_Title_Fa"
    ADVISOR_TITLE_FA = "_field_Advisor_Title_Fa"
    AREA_OF_STUDY_TITLE_FA = "_field_AreaOfStudy_Title_Fa"
    AUTHOR_TITLE_FA = "_field_Author_Title_Fa"
    SUPERVISOR_TITLE_FA = "_field_Supervisor_Title_Fa"
    TITLE_TITLE_FA = "_field_Title_Title_Fa"
    ADVISOR_TITLE_EN = "_field_Advisor_Title_En"
    AREA_OF_STUDY_TITLE_EN = "_field_AreaOfStudy_Title_En"
    AUTHOR_TITLE_EN = "_field_Author_Title_En"
    SUPERVISOR_TITLE_EN = "_field_Supervisor_Title_En"
    TITLE_TITLE_EN = "_field_Title_Title_En"
    SUPERVISOR_FA = "_field_Supervisor_Fa"
    ADVISOR_FA = "_field_Advisor_Fa"
    AUTHOR_FA = "_field_Author_Fa"
    DEFENSE_DATE_FA = "_field_DefenseDate_Fa"
    ACADEMIC_DEGREE_FA = "_field_AcademicDegree_Fa"
    NAME_OF_COURSE_FA = "_field_NameOfCourse_Fa"
    IN_THE_NAME_OF_ALLAH = "_field_InTheNameOfAllah"
    ABSTRACT_FA = "_field_Abstract_Fa"
    KEYWORDS_FA = "_field_Keywords_Fa"
    ABSTRACT_EN = "_field_Abstract_En"
    KEYWORDS_EN = "_field_Keywords_En"
    DEDICATION_FA = "_field_Dedication_Fa"
    ACKNOWLEDGMENT_FA = "_field_Acknowledgment_Fa"
    UNIVERSITY_EN = "_field_University_En"
    BRANCH_EN = "_field_Branch_En"
    DEPARTMENT_EN = "_field_Department_En"
    GROUP_EN = "_field_Group_En"
    FIELD_OF_STUDY_EN = "_field_FieldOfStudy_En"
    AREA_OF_STUDY_EN = "_field_AreaOfStudy_En"
    TITLE_EN = "_field_Title_En"
    SUPERVISOR_EN = "_field_Supervisor_En"
    ADVISOR_EN = "_field_Advisor_En"
    AUTHOR_EN = "_field_Author_En"
    DEFENSE_DATE_EN = "_field_DefenseDate_En"
    ACADEMIC_DEGREE_EN = "_field_AcademicDegree_En"
    DEFENSE_LOCATION_FA = "_field_DefenseLocation_Fa"
    EXAMINER_FA = "_field_Examiner_Fa"
    EXAMINER_TITLE_FA = "_field_Examiner_Title_Fa"


def chapter_title_tag(n):
    return f"_field_Chapter{n}_Title"


def hidden_chapter_title_tag(n):
    return f"_field_Hidden_Chapter{n}_Title"


class Page(str, Enum):
    PERSIAN_IDENTITY = "_page_PersianIdentity"
    IN_THE_NAME_OF_ALLAH = "_page_InTheNameOfAllah"
    DEFENSE_MEETING = "_page_DefenseMeeting"
    LEGAL_RIGHTS = "_page_LegalRights"
    RESEARCH_ETHICS = "_page_ResearchEthics"
    DEDICATION = "_page_Dedication"
    ACKNOWLEDGMENT = "_page_Acknowledgment"
    PERSIAN_ABSTRACT = "_page_PersianAbstract"
    TABLE_OF_CONTENTS = "_page_TableOfContents"
    TABLE_OF_FIGURES = "_page_TableOfFigures"
    TABLE_OF_TABLES = "_page_TableOfTables"
    ABBREVIATIONS = "_page_Abbreviations"
    PREFACE = "_page_Preface"
    APPENDICES = "_page_Appendices"
    ENDNOTES = "_page_Endnotes"
    GLOSSARY = "_page_Glossary"
    SOURCES = "_page_Sources"
    ENGLISH_ABSTRACT = "_page_EnglishAbstract"
    ENGLISH_IDENTITY = "_page_EnglishIdentity"
    CHAPTER1 = "_page_Chapter1"
    CHAPTER2 = "_page_Chapter2"
    CHAPTER3 = "_page_Chapter3"
    CHAPTER4 = "_page_Chapter4"
    CHAPTER5 = "_page_Chapter5"
    CHAPTER6 = "_page_Chapter6"
    CHAPTER7 = "_page_Chapter7"
    CHAPTER8 = "_page_Chapter8"
    CHAPTER9 = "_page_Chapter9"
    CHAPTER10 = "_page_Chapter10"
    # در یزدنگار استفاده نمیشه
    TABLE_OF_MAPS = "_page_TableOfMaps"
    EVALUATION_FORM = "_page_EvaluationForm"
    ORIGINALITY_COMMITMENT = "_page_OriginalityCommitment"
    FORM_B = "_page_FormB"


class VariableField(str, Enum):
    NAME_OF_COURSE_FA = "_variable_field_NameOfCourse_Fa"
    ABSTRACT_FA = "_variable_field_Abstract_Fa"
    UNIVERSITY_FA = "_variable_field_University_Fa"
    UNIVERSITY_EN = "_variable_field_University_En"
    BRANCH_FA = "_variable_field_Branch_Fa"
    BRANCH_EN = "_variable_field_Branch_En"
    DEPARTMENT_FA = "_variable_field_Department_Fa"
    DEPARTMENT_EN = "_variable_field_Department_En"
    GROUP_FA = "_variable_field_Group_Fa"
    GROUP_EN = "_variable_field_Group_En"
    FIELD_OF_STUDY_FA = "_variable_field_FieldOfStudy_Fa"
    FIELD_OF_STUDY_EN = "_variable_field_FieldOfStudy_En"
    AREA_OF_STUDY_FA = "_variable_field_AreaOfStudy_Fa"
    AREA_OF_STUDY_EN = "_variable_field_AreaOfStudy_En"
    TITLE_FA = "_variable_field_Title_Fa"
    TITLE_EN = "_variable_field_Title_En"
    SUPERVISOR_FA = "_variable_field_Supervisor_Fa"
    SUPERVISOR_EN = "_variable_field_Supervisor_En"
    ADVISOR_FA = "_variable_field_Advisor_Fa"
    ADVISOR_EN = "_variable_field_Advisor_En"
    AUTHOR_FA = "_variable_field_Author_Fa"
    AUTHOR_EN = "_variable_field_Author_En"
    DEFENSE_DATE_FA = "_variable_field_DefenseDate_Fa"
    DEFENSE_DATE_EN = "_variable_field_DefenseDate_En"
    ACADEMIC_DEGREE_FA = "_variable_field_AcademicDegree_Fa"
    ACADEMIC_DEGREE_EN = "_variable_field_AcademicDegree_En"
    ABSTRACT_EN = "_variable_field_Abstract_En"
    KEYWORDS_EN = "_variable_field_Keywords_En"


class VariableType(str, Enum):
    DOCUMENT = "_variable_type_Document"
    TEMPLATE = "_variable_type_Template"


class VariableId(str, Enum):
    HARDWARE = "_variable_id_Hardware"
    DOCUMENT = "_variable_id_Document"
    TEMPLATE = "_variable_id_Template"
    UNIVERSITY = "_variable_id_University"
    ACADEMIC_DEGREE = "_variable_id_AcademicDegree"
    GUID = "_variable_id_GUID"


class VariableVersion(str, Enum):
    ADD_IN = "_variable_version_AddIn"
    TEMPLATE = "_variable_version_Template"


class VariableDocument(str, Enum):
    POSITION_CURRENT_PAGE = "_variable_document_PositionCurrentPage"
    DEFAULT_PERSIAN_FONT = "_variable_document_DefaultPersianFont"
    DEFAULT_ENGLISH_FONT = "_variable_document_DefaultEnglishFont"
    SHARED_DOCUMENT = "_variable_document_SharedDocument"


class VariableOption(str, Enum):
    BIBLIOGRAPHY_STYLE = "_variable_option_BibliographyStyle"
    FOOTNOTE_SEPARATOR_TYPE = "_variable_option_FootnoteSeparatorType"
    FOOTNOTE_STYLE = "_variable_option_FootnoteStyle"
    FOOTNOTE_NUMBER_STYLE = "_variable_option_FootnoteNumberStyle"
    TABLE_OF_CONTENTS_STYLE = "_variable_option_TableOfContentsStyle"


class VariableServer(str, Enum):
    VERSION_NUMBER = "_variable_server_VersionNumber"
    USER_TOKEN = "_variable_server_UserToken"
    DOCUMENT_ID = "_variable_server_DocumentID"
    UPDATED_AT = "_variable_server_UpdatedAt"
    UPDATED_FILE = "_variable_server_UpdatedFile"
    UPDATED_CONFIG = "_variable_server_UpdatedConfig"

class UniversityControl(str, Enum):
    DOCUMENT_ID = "_university_DocumentID"
    DOCUMENT_EDITING = "_university_DocumentEditing"