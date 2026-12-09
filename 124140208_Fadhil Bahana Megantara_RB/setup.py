import os

from setuptools import find_packages, setup

here = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(here, 'README.md'), encoding='utf-8') as f:
    README = f.read()

requires = [
    'alembic',
    'plaster_pastedeploy',
    'pyramid',
    'pyramid_debugtoolbar',
    'pyramid_retry',
    'pyramid_tm',
    'SQLAlchemy>=2.0.31',
    'transaction',
    'zope.sqlalchemy',
    'waitress',
    'psycopg2-binary',
    'marshmallow>=3.19,<4',
    'python-dotenv',
]

tests_require = [
    'WebTest',
    'pytest>=3.7.4',
    'pytest-cov',
]

setup(
    name='books_api',
    version='0.1',
    description='BooksAPI - REST API Penulis & Buku dengan Pyramid',
    long_description=README,
    long_description_content_type='text/markdown',
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Pyramid',
        'Topic :: Internet :: WWW/HTTP',
        'Topic :: Internet :: WWW/HTTP :: WSGI :: Application',
    ],
    author='Fadhil Bahana Megantara',
    packages=find_packages(exclude=['tests']),
    include_package_data=True,
    zip_safe=False,
    extras_require={'testing': tests_require},
    install_requires=requires,
    entry_points={
        'paste.app_factory': [
            'main = books_api:main',
        ],
    },
)
