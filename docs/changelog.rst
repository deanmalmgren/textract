Change Log
==========

This project uses `semantic versioning <http://semver.org/>`_ to
track version numbers, where backwards incompatible changes
(highlighted in **bold**) bump the major version of the package.

NEXT RELEASE
-------------------

.. THANKS FOR CONTRIBUTING; ADD YOUR UNRELEASED CHANGES HERE!

* Fix shell completion of the filename argument raising ``TypeError``
  (`#624`_ by `@q-quentin`_)
* Update locked dependencies and pin all GitHub Actions to commit SHAs
* **Drop support for Python 3.10, now requiring 3.11+**, because current
  security releases of dependencies such as Pillow need it
* Raise the minimum versions of ``Pillow`` (13.0.0), ``lxml`` (6.1.0) and
  ``pdfminer.six`` (20251230) to exclude releases with known vulnerabilities
* Add the ``audio`` extra. ``SpeechRecognition`` is still installed by default,
  but **from 3.0 extracting text from** ``.wav``, ``.mp3`` **and** ``.ogg``
  **files will need** ``pip install "textract[audio]"`` (`#451`_)
* If you freeze textract with cx_Freeze, add ``encodings`` to ``packages``,
  because ``chardet`` 7.8 needs the CJK codecs at import

.. TODO before release: move the entries below to the 3.0 section

* **Stop installing** ``SpeechRecognition`` **by default. Extracting text from**
  ``.wav``, ``.mp3`` **and** ``.ogg`` **files now needs** ``pip install
  "textract[audio]"``, which halves the size of a default install (`#451`_)
* Name the extra to install when ``SpeechRecognition`` or ``pocketsphinx`` is
  missing. ``method="sphinx"`` without ``pocketsphinx`` now raises
  ``MissingModuleError`` instead of ``UnknownMethod``

2.1.0
-------------------

* Publish a wheel alongside the sdist on PyPI (`#560`_ by `@KyleKing`_)
* **Drop support for Python 3.9, now requiring 3.10+** (`#585`_ by `@KyleKing`_)
* Publish a ``-full`` Docker image to GHCR with all system dependencies
  preinstalled except LibreOffice, which most users don't need; includes
  pocketsphinx for offline audio transcription (`#600`_ by `@KyleKing`_)
* Minor nitpick to remove unused line (`#559`_ by `@KyleKing`_)
* Utilize openpyxl for xlsx after xlrd dropped support (`#572`_ by `@KyleKing`_)
* Prevent opening a cmd window with ``Popen()`` on Windows (`#574`_ by
  `@KyleKing`_)
* Replace unmaintained ``antiword`` with LibreOffice for ``.doc`` extraction
  (`#582`_ by `@KyleKing`_)
* Add ``.ods`` spreadsheet support (`#583`_ by `@KyleKing`_)
* Report which file extension triggered a missing module or missing
  executable error (`#575`_ by `@KyleKing`_)
* Standardize PDF text extraction to UTF-8 to avoid mangled non-Latin text
  (`#596`_ by `@KyleKing`_)
* Honor ``input_encoding`` in the csv, json, eml, and html parsers and add
  the ``--input-encoding`` CLI flag; introduces ``DecodedParser`` base class
  for parsers that operate on decoded text. A valid but incorrect
  ``input_encoding`` now raises a friendly ``InvalidInputEncoding`` error
  instead of a raw ``UnicodeDecodeError`` (`#573`_ by `@KyleKing`_)
* Beta: accept in-memory and streamed input via ``process_bytes``,
  ``process_stream``, and CLI ``-`` stdin, normalized through a new
  ``Source`` abstraction. csv reads lazily with an explicit
  ``input_encoding`` instead of buffering the whole document; docx opens
  in memory via the new ``BytesParser`` base class. **The core now invokes
  ``parser.process_source(source, ...)`` instead of ``parser.process(filename,
  ...)``, so third-party parsers that override ``process`` must migrate to
  ``process_source`` (or ``extract``/``extract_from_text``/
  ``extract_from_bytes``, which are still honored)** (`#588`_ by `@KyleKing`_)

2.0.0
-------------------

* Major modernization of textract absorbing the `textract-py3` fork (`#543`_ by `@KyleKing`_)

  * Implement GitHub Actions CI/CD and improve test coverage
  * Fix minor inconsistencies on Windows
  * Resolve dependency specification errors by migrating to uv
  * Update some minimum dependency versions and sets minimum Python to 3.9
  * Migrate to PyPi Trusted Publisher for releases

* Multiple Fixes:

  * Return null on empty stream (`#422`_ by `@TheElementalOfDestruction`_)
  * Enable encoding detection for the txt parser (`#456`_ by `@LoicGrobol`_)
  * Catch ShellError from pdf2txt.py (`#495`_ by `@dhrim`_)
  * Support python3.12 (`#502`_ by `@branchv`_)

* Documentation Updates

  * Add colons to issue template for consistency (`#520`_ by `@mcp292`_)
  * Fix a few typos (`#430`_ by `@timgates42`_)

1.6.5
-------------------

* switched epub parsing to MIT license compatible package (`#411`_ by
  `@jhale1805`_)

1.6.4
-------------------

* several bug fixes, including:

  * fixing dependency declarations (`#162`_ by `@lillypad`_)

1.6.1
-------------------

* several bug fixes, including:

  * fixing the readthedocs build (`#150`_)

1.6.0
-------------------

* Let the user provide file extension as an argument when the file name has no
  extension (`#148`_ by `@motazsaad`_)

* Added ability to parse audio with ``pocketsphinx`` (`#122`_ by `@barrust`_)

* Added ability to parse ``.psv`` and ``.tsv`` files (`#141`_)

* several bug fixes, including:

  * checking for the importability of a parser rather than the presense of the
    file (`#136`_ by `@AusIV`_)

  * manage versions with `bumpversion <https://pypi.python.org/pypi/bumpversion>`_
    (`#146`_)

  * properly reporting on missing external dependencies (`#139`_ by `@AusIV`_)

  * pin `chardet` to version 2.1.1 to avoid decode errors (`#107`_)

  * avoid unicode decode error with html parser (`#147`_ by `@suned`_)

  * enabling autocomplete and improving error handling (`#149`_)

1.5.0
-----

* Added python 3 support, including pdfminer (`#104`_ by `@sirex`_ via `#126`_)

* Python 3 support for ``pdfminer`` using ``pdfminer.six`` (`#116`_ by
  `@jaraco`_ via `#126`_)

* fixed security vulnerability by properly using subprocess.call (`#114`_ by
  `@pierre-ernst`_)

* updating to ``tesseract`` 3.03 (`#127`_)

* adding a ``.tif`` synonym for ``.tiff`` files (`#113`_ by `@onionradish`_)

* improved ``.docx`` support using ``docx2txt`` (`#100`_ by `@ankushshah89`_)

* several bug fixes, including:

  * including all requirements for ``Pillow`` (`#119`_ by `@akoumjian`_)

1.4.0
-----

* added layout preservation option for pdftotext pdf extractor (`#93`_ by
  `@ankushshah89`_)

* added simple support for extensionless filenames, treating them as plain
  ``.txt`` files (`#85`_)

* several bug fixes, including:

  * now extracting the text in tables from docx files at the end of the text
    extraction (`#92`_ by `@jsmith-mploir`_)

  * faster testing framework by only rebuilding test data when needed (`#90`_)

  * fixed ``.html`` and ``.epub`` parsers to deal with beautifulsoup4
    upgrades

  * using official ``msg-extractor`` now that it has a native ``setup.py``

  * updated tests for ``.html``, ``.ogg``, ``.wav``, and ``.mp3`` file types to
    be consistent with more recent versions of the underlying packages.

1.3.0
-----

* support for ``.rtf`` files (`#84`_)

* support for ``.msg`` files (`#87`_ and `#17`_ by `@anthonygarvan`_)

1.2.0
-----

* support for ``.tiff`` files (`#81`_)

* added support for other languages for tesseract (`#76`_ by `@anderser`_)

* added ``--option/-O`` flag to pass arbitrary arguments for things like
  languages into textract

* several bug fixes, including:

  * fix bug with doing OCR on multi-page pdfs and removing temporary directory
    (`#82`_ by `@pudo`_)

  * correctly accounting for whitespace in ``.odt`` documents (`#79`_
    by `@evfredericksen`_)

  * standardizing testing environment to be compatible with different versions
    of third-party command line tools (`#78`_)

1.1.0
-----

* support for ``.wav``, ``.mp3``, and ``.ogg`` files (`#56`_ and
  `#62`_ by `@arvindch`_)

* support for ``.csv`` files (`#64`_)

* support for scanned ``.pdf`` files with tesseract (`#66`_ by
  `@pudo`_)

* support for ``.htm`` files (`#69`_)

* several bug fixes, including:

  * ``.odt`` parser now correctly extracts text in order (`#61`_ by
    `@levivm`_)

  * fixed Docker development environment compatability with the
    Vagrant VM environment (`#73`_ by `@ShawnMilo`_)

* several internal improvements, including:

  * improvements in the python documentation (`#70`_)

  * improved html output with reduced whitespace around inline
    elements in output text (`#58`_ by `@eiotec`_)

1.0.0
-----

* **standardized encoding of output with** ``-e/--encoding`` **option**
  (`#39`_)

* support for ``.xls`` and ``.xlsx`` files (`#42`_ and `#55`_ by `@levivm`_)

* support for ``.epub`` files (`#40`_ by `@kokxx`_)

* several bug fixes, including:

  * removing tesseract version info from output of image parsers
    (`#48`_)

  * problems with spaces in filenames (`#53`_)

  * concurrancy problems with tesseract (`#44`_ by `@ShawnMilo`_,
    `#41`_ by `@christomitov`_)

* several internal improvements, including:

  * switching to using class-based parsers to abstract away the common
    functionality between different parser classes (`#39`_)

  * switching to using a python-based test suite and added
    standardized text tests to make sure output is consistent across
    file types (`#49`_)

  * including support for Docker-based testing (`#46`_ by `@ShawnMilo`_)

0.5.1
-----

* several bug fixes, including:

  * documentation fixes

  * shell commands hanging on large files (`#33`_)

0.5.0
-----

* support for ``.json`` files (`#13`_ by `@anthonygarvan`_)

* support for ``.odt`` files (`#29`_ by `@christomitov`_)

* support for ``.ps`` files (`#25`_)

* support for ``.gif``, ``.jpg``, ``.jpeg``, and ``.png`` files
  (`#30`_ by `@christomitov`_)

* several bug fixes, including:

  * improved fallback handling in ``.pdf`` parser if the ``pdftotext``
    command line utility isn't installed (`#26`_)

  * improved documentation for installation instructions on non-Ubuntu
    operating systems (`#21`_, `#26`_)

* several internal improvements, including:

  * cleaned up implementation of extension parsers to avoid magic

0.4.0
-----

* support for ``.html`` files (`#7`_)

* support for ``.eml`` files (`#4`_)

* automated the documentation for the python package using
  sphinx-apidoc in docs/Makefile (`#9`_)

0.3.0
-----

* support for ``.txt`` files, haha (`#8`_)

* fixed installation bug with not properly including requirements
  files in the manifest

0.2.0
-----

* support for ``.doc`` files (`#2`_)

* support for ``.pdf`` files (`#3`_)

* several bug fixes, including:

  * fixing tab complete bug no file paths (`#6`_)

  * fixing tests to make sure the work properly on travis-ci

0.1.0
-----

* Initial release, support for ``.docx`` and ``.pptx``

.. list of contributors that are linked to above. putting links here
.. to make the text above relatively clean

.. _@q-quentin: https://github.com/q-quentin
.. _@akoumjian: https://github.com/akoumjian
.. _@anthonygarvan: https://github.com/anthonygarvan
.. _@anderser: https://github.com/anderser
.. _@ankushshah89: https://github.com/ankushshah89
.. _@arvindch: https://github.com/arvindch
.. _@barrust: https://github.com/barrust
.. _@branchv: https://github.com/branchv
.. _@AusIV: https://github.com/AusIV
.. _@christomitov: https://github.com/christomitov
.. _@dhrim: https://github.com/dhrim
.. _@eiotec: https://github.com/eiotec
.. _@evfredericksen: https://github.com/evfredericksen
.. _@jaraco: https://github.com/jaraco
.. _@jhale1805: https://github.com/jhale1805
.. _@jsmith-mploir: https://github.com/jsmith-mploir
.. _@kokxx: https://github.com/Kokxx
.. _@KyleKing: https://github.com/KyleKing
.. _@levivm: https://github.com/levivm
.. _@lillypad: https://github.com/lillypad
.. _@LoicGrobol: https://github.com/LoicGrobol
.. _@mcp292: https://github.com/mcp292
.. _@motazsaad: https://github.com/motazsaad
.. _@onionradish: https://github.com/onionradish
.. _@pierre-ernst: https://github.com/pierre-ernst
.. _@pudo: https://github.com/pudo
.. _@ShawnMilo: https://github.com/ShawnMilo
.. _@sirex: https://github.com/sirex
.. _@suned: https://github.com/suned
.. _@TheElementalOfDestruction: https://github.com/TheElementalOfDestruction
.. _@timgates42: https://github.com/timgates42

.. list of issues that have been resolved. putting links here to make
.. the text above relatively clean

.. _#624: https://github.com/deanmalmgren/textract/pull/624
.. _#2: https://github.com/deanmalmgren/textract/issues/2
.. _#3: https://github.com/deanmalmgren/textract/issues/3
.. _#4: https://github.com/deanmalmgren/textract/issues/4
.. _#6: https://github.com/deanmalmgren/textract/issues/6
.. _#7: https://github.com/deanmalmgren/textract/issues/7
.. _#8: https://github.com/deanmalmgren/textract/issues/8
.. _#9: https://github.com/deanmalmgren/textract/issues/9
.. _#13: https://github.com/deanmalmgren/textract/issues/13
.. _#17: https://github.com/deanmalmgren/textract/issues/17
.. _#21: https://github.com/deanmalmgren/textract/issues/21
.. _#25: https://github.com/deanmalmgren/textract/issues/25
.. _#26: https://github.com/deanmalmgren/textract/issues/26
.. _#29: https://github.com/deanmalmgren/textract/issues/29
.. _#30: https://github.com/deanmalmgren/textract/issues/30
.. _#33: https://github.com/deanmalmgren/textract/issues/33
.. _#39: https://github.com/deanmalmgren/textract/issues/39
.. _#40: https://github.com/deanmalmgren/textract/issues/40
.. _#41: https://github.com/deanmalmgren/textract/issues/41
.. _#42: https://github.com/deanmalmgren/textract/issues/42
.. _#44: https://github.com/deanmalmgren/textract/issues/44
.. _#46: https://github.com/deanmalmgren/textract/issues/46
.. _#48: https://github.com/deanmalmgren/textract/issues/48
.. _#49: https://github.com/deanmalmgren/textract/issues/49
.. _#53: https://github.com/deanmalmgren/textract/issues/53
.. _#55: https://github.com/deanmalmgren/textract/issues/55
.. _#56: https://github.com/deanmalmgren/textract/issues/56
.. _#58: https://github.com/deanmalmgren/textract/issues/58
.. _#61: https://github.com/deanmalmgren/textract/issues/61
.. _#62: https://github.com/deanmalmgren/textract/issues/62
.. _#64: https://github.com/deanmalmgren/textract/issues/64
.. _#66: https://github.com/deanmalmgren/textract/issues/66
.. _#69: https://github.com/deanmalmgren/textract/issues/69
.. _#70: https://github.com/deanmalmgren/textract/issues/70
.. _#73: https://github.com/deanmalmgren/textract/issues/73
.. _#76: https://github.com/deanmalmgren/textract/issues/76
.. _#78: https://github.com/deanmalmgren/textract/issues/78
.. _#79: https://github.com/deanmalmgren/textract/issues/79
.. _#81: https://github.com/deanmalmgren/textract/issues/81
.. _#82: https://github.com/deanmalmgren/textract/issues/82
.. _#84: https://github.com/deanmalmgren/textract/issues/84
.. _#85: https://github.com/deanmalmgren/textract/issues/85
.. _#87: https://github.com/deanmalmgren/textract/issues/87
.. _#90: https://github.com/deanmalmgren/textract/issues/90
.. _#92: https://github.com/deanmalmgren/textract/issues/92
.. _#93: https://github.com/deanmalmgren/textract/issues/93
.. _#100: https://github.com/deanmalmgren/textract/issues/100
.. _#104: https://github.com/deanmalmgren/textract/issues/104
.. _#107: https://github.com/deanmalmgren/textract/issues/107
.. _#113: https://github.com/deanmalmgren/textract/issues/113
.. _#114: https://github.com/deanmalmgren/textract/issues/114
.. _#116: https://github.com/deanmalmgren/textract/issues/116
.. _#119: https://github.com/deanmalmgren/textract/issues/119
.. _#122: https://github.com/deanmalmgren/textract/issues/122
.. _#126: https://github.com/deanmalmgren/textract/issues/126
.. _#127: https://github.com/deanmalmgren/textract/issues/127
.. _#136: https://github.com/deanmalmgren/textract/issues/136
.. _#139: https://github.com/deanmalmgren/textract/issues/139
.. _#141: https://github.com/deanmalmgren/textract/issues/141
.. _#146: https://github.com/deanmalmgren/textract/issues/146
.. _#147: https://github.com/deanmalmgren/textract/issues/147
.. _#148: https://github.com/deanmalmgren/textract/issues/148
.. _#149: https://github.com/deanmalmgren/textract/issues/149
.. _#150: https://github.com/deanmalmgren/textract/issues/150
.. _#162: https://github.com/deanmalmgren/textract/issues/162
.. _#411: https://github.com/deanmalmgren/textract/issues/411
.. _#422: https://github.com/deanmalmgren/textract/pull/422
.. _#430: https://github.com/deanmalmgren/textract/pull/430
.. _#456: https://github.com/deanmalmgren/textract/pull/456
.. _#495: https://github.com/deanmalmgren/textract/pull/495
.. _#502: https://github.com/deanmalmgren/textract/pull/502
.. _#520: https://github.com/deanmalmgren/textract/pull/520
.. _#543: https://github.com/deanmalmgren/textract/pull/543
.. _#559: https://github.com/deanmalmgren/textract/pull/559
.. _#560: https://github.com/deanmalmgren/textract/pull/560
.. _#572: https://github.com/deanmalmgren/textract/pull/572
.. _#573: https://github.com/deanmalmgren/textract/pull/573
.. _#574: https://github.com/deanmalmgren/textract/pull/574
.. _#575: https://github.com/deanmalmgren/textract/pull/575
.. _#582: https://github.com/deanmalmgren/textract/pull/582
.. _#583: https://github.com/deanmalmgren/textract/pull/583
.. _#585: https://github.com/deanmalmgren/textract/pull/585
.. _#588: https://github.com/deanmalmgren/textract/pull/588
.. _#596: https://github.com/deanmalmgren/textract/pull/596
.. _#600: https://github.com/deanmalmgren/textract/pull/600
.. _#451: https://github.com/deanmalmgren/textract/issues/451
