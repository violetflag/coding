"""where things are: REPO (this repository), WORK (big intermediate files; set PHOTOROOM to put them elsewhere)"""
import os
HERE=os.path.dirname(os.path.abspath(__file__))+'/'; REPO=os.path.abspath(HERE+'../..')+'/'; WORK=os.path.abspath(os.environ.get('PHOTOROOM',HERE+'work'))+'/'; TEX=REPO+'public/textures/'
os.makedirs(WORK+'out',exist_ok=True)
