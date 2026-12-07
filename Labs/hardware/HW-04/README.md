# HW-04: Raspberry Pi 5 image

Needed by: the Day 7 lab and the Day 8 lab. Days 9 to 15 use the same card.

## Files

| File | Runs on | Content |
|---|---|---|
| `setup_pi.sh` | master Raspberry Pi | Installs the system packages, the three environments, Ollama, and the network tools |
| `check_pi.sh` | each Raspberry Pi | Prints PASS or FAIL for the system, the camera, the environments, and the tools |
| `prepare_master.sh` | master Raspberry Pi | Cleans the card before the copy, then shuts down |
| `set_hostname.sh` | each copy | Sets `pi-NN`, makes new SSH keys and a new machine identity |

## Steps

### 1. Write the master card

1. Install Raspberry Pi Imager on the laptop (`www.raspberrypi.com/software`).
2. Select the device **Raspberry Pi 5** and the system
   **Raspberry Pi OS (64-bit)**.
3. Open the settings of the Imager before you write. Set:
   - host name: `pi-00`
   - user name: `edge`, and a password
   - Wi-Fi: the name and the password of the lab router (`HW-09`)
   - SSH: enabled, with password
   - time zone and keyboard layout
4. Write the card. Put it in the Raspberry Pi and connect the power.
5. Wait some minutes for the first start. Then connect:

   ```bash
   ssh edge@pi-00.local
   ```

   If the name does not work, read the IP address in the device list of the
   router and use `ssh edge@IP_ADDRESS`.

### 2. Connect the camera and the cooler

1. Remove the power first.
2. Install the active cooler. Connect its cable to the fan connector.
3. Connect the Camera Module 3 with the cable for the Raspberry Pi 5. The
   Raspberry Pi 5 has a smaller camera connector than older models.
4. Connect the power again.

The Camera Module 3 needs no change of `config.txt`. The operating system
finds it. The book changes `config.txt` only for other camera types.

### 3. Run the setup script

Copy this folder to the Raspberry Pi, then run the script:

```bash
scp -r Labs/hardware/HW-04 edge@pi-00.local:~/
ssh edge@pi-00.local
bash ~/HW-04/setup_pi.sh
```

The script writes its output to `~/setup_pi.log`. It installs these parts:

| Part | Content | Used on |
|---|---|---|
| `base` | System update, `python3-picamera2`, camera tools, `git`, `htop`, `ffmpeg` | all days |
| `litert` | `~/tflite_env`: `numpy`, `pillow`, `matplotlib`, `opencv-python`, `ai-edge-litert`, `onnx`, `onnxruntime`, Jupyter | Days 7 and 9 |
| `yolo` | `~/yolo`: `torch`, `torchvision`, `ultralytics` 8.4.171, `ncnn`, `ai-edge-litert`, `paho-mqtt`, `psutil`, `prometheus-client`, `flask`, Jupyter | Days 8, 11, 13 |
| `slm` | Ollama, and `~/ollama`: `ollama`, `requests`, `pydantic`, Jupyter | Day 10 |
| `network` | `iperf3`, `mosquitto`, `mosquitto-clients`, `avahi-utils` | Days 11 to 13 |

To install one part only, name it: `bash ~/HW-04/setup_pi.sh yolo`.

### 4. Add the other preparations

Do these steps on the master card before the copy:

| Folder | Content |
|---|---|
| `HW-05` | Download the language models |
| `HW-06` | Install MediaMTX |
| `HW-07` | Set the Mosquitto broker for the lab network |
| `HW-08` | Install Prometheus and Grafana |

### 5. Check the master

```bash
bash ~/HW-04/check_pi.sh
```

All lines must show `PASS`. The last line is `RESULT: PASS`.

To use an environment:

```bash
source ~/yolo/bin/activate
```

To start Jupyter for a laptop in the same network (from the book):

```bash
jupyter lab --ip=0.0.0.0 --no-browser
```

Open the address that the command prints. Replace the host with
`pi-NN.local`.

### 6. Copy the master card

1. On the master:

   ```bash
   bash ~/HW-04/prepare_master.sh
   ```

   The Raspberry Pi shuts down. Wait until the green LED is off.

2. Put the master card in the card reader of a Linux laptop. Find its device
   name with `lsblk`. In the commands below, `/dev/sdX` is that device.

   **A wrong device name destroys the data of that device.** Compare the size
   in `lsblk` with the size of the card.

3. Read the card into an image file:

   ```bash
   sudo dd if=/dev/sdX of=edgeai-master.img bs=4M status=progress conv=fsync
   ```

4. Optional: make the image smaller with PiShrink
   (`github.com/Drewsif/PiShrink`). A small image is faster to write. It also
   fits on a card that is some megabytes smaller than the master card. The
   system grows to the full card at the first start.

   ```bash
   sudo pishrink.sh edgeai-master.img
   ```

5. Write the image to each card. Use Raspberry Pi Imager: select
   `Use custom`, select `edgeai-master.img`, and select no change of the
   settings. Or use `dd`:

   ```bash
   sudo dd if=edgeai-master.img of=/dev/sdX bs=4M status=progress conv=fsync
   ```

On macOS and Windows, Raspberry Pi Imager writes the image. To read the
master card, use a Linux computer, or the Raspberry Pi itself with a USB card
reader.

### 7. Give each copy its identity

Start **one** copy at a time. All copies have the name `pi-00` before this
step, so two new copies in the network have the same name.

```bash
ssh edge@pi-00.local
sudo bash ~/HW-04/set_hostname.sh 07
```

The Raspberry Pi starts again with the name `pi-07`. Put a label with the
group number on the board and on the card.

The laptop can refuse the connection, because the key of `pi-00.local`
changed. Remove the old key first:

```bash
ssh-keygen -R pi-00.local
```

### 8. Shut down

Always shut down before you remove the power (from the book):

```bash
sudo shutdown -h now
```

Wait until the green LED is off.
