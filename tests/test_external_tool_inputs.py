"""Make sure external programs only ever see the file textract was given."""

import shutil
from pathlib import Path

import pytest

import textract
from textract.exceptions import ExtensionNotSupported, UnrecognizedImage
from textract.parsers import audio, rtf_parser
from textract.parsers.utils import ShellParser, Source

_FIXTURES = Path(__file__).resolve().parent


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.mark.parametrize("name", ["a.ps", "./a.ps", "-a.ps"])
def test_as_path_is_absolute(workdir, name):
    with Source.from_path(name).as_path() as path:
        assert path == workdir / Path(name).name


@pytest.mark.parametrize("name", ["-a.pdf", "@a.pdf", "%a.pdf"])
@pytest.mark.skipif(shutil.which("pdftotext") is None, reason="needs pdftotext")
def test_leading_punctuation_in_relative_filename(workdir, name):
    fixture = _FIXTURES / "pdf" / "raw_text.pdf"
    shutil.copyfile(fixture, name)
    assert textract.process(name) == textract.process(str(fixture))


def test_sox_opens_exactly_the_given_file(workdir, monkeypatch):
    commands = []
    monkeypatch.setattr(ShellParser, "run", lambda self, args: commands.append(args))
    audio.Parser().convert_to_wav("song [ab].mp3")
    (command,) = commands
    assert "--no-glob" in command
    assert command[-2] == str(workdir / "song [ab].mp3")


@pytest.mark.parametrize("name", ["list.m3u", "list.PLS"])
def test_playlists_are_not_audio(workdir, name):
    Path(name).write_text("song.wav\n")
    with pytest.raises(ExtensionNotSupported):
        textract.process(name, extension="mp3")


@pytest.mark.parametrize("extension", ["png", "jpg", "tiff"])
def test_image_parsers_reject_non_images(workdir, extension):
    filename = f"not_an_image.{extension}"
    Path(filename).write_text("plain text\n")
    with pytest.raises(UnrecognizedImage):
        textract.process(filename)


@pytest.mark.skipif(shutil.which("unrtf") is None, reason="needs unrtf")
def test_rtf_pictures_are_not_written_to_working_directory(workdir):
    Path("in.rtf").write_text(
        r"{\rtf1\ansi before {\pict\pngblip 89504e470d0a1a0a} after\par}"
    )
    text = rtf_parser.Parser().extract("in.rtf")
    assert b"before" in text and b"after" in text
    assert [p.name for p in workdir.iterdir()] == ["in.rtf"]
