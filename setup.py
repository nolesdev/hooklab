from setuptools import setup, find_packages

setup(
    name='hooklab',
    version='0.1.0',
    description='Local webhook inspector, tester and replayer - debug webhooks like a pro',
    author='nolesdev',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'Flask>=3.0.0',
        'Flask-SocketIO>=5.3.6',
        'requests>=2.31.0',
        'click>=8.1.7',
        'eventlet>=0.34.3',
        'Pygments>=2.17.2'
    ],
    entry_points={
        'console_scripts': [
            'hooklab=hooklab.cli:cli',
        ],
    },
)
