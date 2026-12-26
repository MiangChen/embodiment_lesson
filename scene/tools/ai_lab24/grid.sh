set -e
bash "$F/start.sh" exact
python3 "$F/arrange.py"
bash "$F/start.sh" room
python3 "$F/joinroom.py"
bash "$F/start.sh" compare
bash "$F/views.sh" hall rear deskplan whole perspective
