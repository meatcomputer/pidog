from setuptools import setup, find_packages

setup(
    name='pidog_server',
    version='0.1',
    packages=find_packages(),
    install_requires=[
        'requests',
        'opencv-python-headless',
        # 'pidog', # Assumed to be installed on the device
        # 'vilib', # Assumed to be installed on the device
    ],
    entry_points={
        'console_scripts': [
            'pidog-server=pidog_server.main:main',
        ],
    },
)
