from setuptools import setup

setup(
    name="usfm-converter",
    version="0.1.1-alpha",
    py_modules=["usfm_to_srt", "validator"],
    install_requires=[
        "usfm-grammar>=3.1.2",
    ],
    description="Convert USFM Bible files + timing data to SRT subtitle format for video generation.",
    author="Bridgeconn",
    python_requires=">=3.7",
)
