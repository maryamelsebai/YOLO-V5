import glob
import os
import sys
#importing ver
try: 
    sys.path.append(glob.glob('C:/Graduation project/CARLA_0.9.10/WindowsNoEditor/PythonAPI/carla/dist/carla-*%d.%d-%s.egg' % (
        sys.version_info.major,
        sys.version_info.minor,
        'win-amd64' if os.name =='nt' else 'linux-x86_64'))[0])
except IndexError:
    pass

import carla

import random
import time
import numpy as np
import cv2
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import math
import open3d as o3d
from matplotlib import cm

IM_WIDTH = 640
IM_HEIGHT = 640

import carla

import torch

import cv2
#from PIL import Image
import torch

  # Import the necessary YOLO model architecture




device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = torch.hub.load('ultralytics/yolov5', 'custom', path='best.pt')
model = model.eval()


def process_img(image):
    i = np.array(image.raw_data)
    i2 = i.reshape((IM_HEIGHT, IM_WIDTH, 4))
    i3 = i2[:, :, :3]
    
    results = model(i3)

    # Get bounding box coordinates and class labels
    bboxes = results.xyxy[0].to('cpu').numpy()
    labels = results.names[0]

        # Draw bounding boxes and labels on the frame
    for bbox in bboxes:
            x1, y1, x2, y2, conf, cls = bbox
            #cv.rectangle(i3, bbox, (255, 0, 0), 1)
            #cv.rectangle(i3, (bbox[0]-2, bbox[1]-20),
                 # (bbox[0]+120, bbox[1]-4), (100, 130, 100), -1)
            cv.rectangle(i3, (int(x1), int(y1)), (int(x2), int(y2)), (255, 0, 0), 1)
           # cv2.putText(frame, labels[int(cls)], (int(x1), int(y1) - 10),
            #            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

        # Display the resulting frame
    cv.imshow('Object Detection', i3)

        # Wait for 'q' key to exit
  
    
    
     #print(fps)
    
    
    cv.waitKey(1)

    
 
actor_list = []
try:
    client = carla.Client('localhost', 2000)
    world = client.get_world()
    blueprint_library = world.get_blueprint_library()
    
    vehicle_bp = world.get_blueprint_library().filter('*mini*')
    #print(bp)

    spawn_point = random.choice(world.get_map().get_spawn_points())
    
    vehicle = world.spawn_actor(vehicle_bp[0], spawn_point)

    vehicle.apply_control(carla.VehicleControl(throttle=0.4, steer=0.0))
    vehicle.set_autopilot(True)  # if you just wanted some NPCs to drive.

    actor_list.append(vehicle)

    # https://carla.readthedocs.io/en/latest/cameras_and_sensors
    # get the blueprint for this sensor
    blueprint = blueprint_library.find('sensor.camera.rgb')
    # change the dimensions of the image
    blueprint.set_attribute('image_size_x', f'{IM_WIDTH}')
    blueprint.set_attribute('image_size_y', f'{IM_HEIGHT}')
    blueprint.set_attribute('fov', '90')

    # Adjust sensor relative to vehicle
    
    spawn_point = carla.Transform(carla.Location(x=0.5, z=1.9))

    # spawn the sensor and attach to vehicle.
    sensor = world.spawn_actor(blueprint, spawn_point, attach_to=vehicle)

    # add sensor to list of actors
    actor_list.append(sensor)
   
    sensor.listen(lambda data:process_img(data))
  

    
    time.sleep(1000)

finally:
    print('destroying actors')
    for actor in actor_list:
        actor.destroy()
    print('done.')