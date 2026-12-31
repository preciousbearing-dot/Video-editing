# Night chase kit
1. `mkdir assets` and download the car (CC BY 4.0, credit Khronos glTF Sample Assets, logos excluded):
   `curl -L -o assets/car.glb https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb`
2. `pip install bpy OpenEXR opencv-python-headless scipy pillow`
3. `python3 tex.py` paints the textures.
4. Still: `python3 render.py --list 60 --scale 40 --samples 20 --out st` then `python3 post.py st/*.exr --out png`.
5. Film: two processes with `--every 0/2` and `--every 1/2`, then `post.py --w 1080`.
6. `sound.py mix.wav` expects the CC0 recordings from the video-editing repository in `sound/files`. Change the path at the top.
