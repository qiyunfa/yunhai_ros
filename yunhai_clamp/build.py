from distutils.core import setup
from distutils.extension import Extension
from Cython.Build import cythonize

# python3 build.py build_ext --inplace
setup(
    ext_modules=cythonize([
        Extension("sdk_can", sources=["./yunhai_clamp/sdk_can.py"]),
        Extension("sdk_motor", sources=["./yunhai_clamp/sdk_motor.py"]),
    ])
)
