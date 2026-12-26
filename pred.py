"""YOLOPv2 ile şerit takibi.

letterbox, lane_line_mask ve show_seg_result fonksiyonları CAIC-AD/YOLOPv2 projesinden
uyarlandı (MIT lisansı): https://github.com/CAIC-AD/YOLOPv2
"""

import argparse

import cv2
import numpy as np
import torch

from lane import SIZE, add_arguments, run

LANE_OFFSET = 120  # tek şerit görünürken şeritten uzaklık (piksel)


def letterbox(img, new_shape=(640, 640), color=(114, 114, 114), auto=True, scaleFill=False, scaleup=True):

    shape = img.shape[:2]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    if not scaleup:
        r = min(r, 1.0)
    ratio = r, r
    new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]

    if auto:
        dw, dh = np.mod(dw, 32), np.mod(dh, 32)

    elif scaleFill:
        dw, dh = 0.0, 0.0
        new_unpad = (new_shape[1], new_shape[0])
        ratio = new_shape[1] / shape[1], new_shape[0] / shape[0]

    dw /= 2
    dh /= 2
    if shape[::-1] != new_unpad:  # resize
        img = cv2.resize(img, new_unpad, interpolation=cv2.INTER_AREA)

    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    img = cv2.copyMakeBorder(img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
    return img, (dw, dh, ratio)


def lane_line_mask(ll):
    ll_predict = ll[:, :, 12:372, :]
    ll_seg_mask = torch.nn.functional.interpolate(ll_predict, scale_factor=2, mode='bilinear')
    ll_seg_mask = torch.round(ll_seg_mask).squeeze(1)
    ll_seg_mask = ll_seg_mask.int().squeeze().cpu().numpy()
    return ll_seg_mask


def show_seg_result(img, mask):
    """Şerit piksellerini kırmızıya boyar, görüntüyü küçültür."""
    lane = mask == 1
    img[lane] = img[lane] * 0.5 + np.array([0, 0, 255]) * 0.5
    return cv2.resize(img, (SIZE, SIZE))


def load_predictor(weights):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    half = device.type == "cuda"  # yarım hassasiyet yalnızca CUDA'da desteklenir
    model = torch.jit.load(weights, map_location=device).eval()
    if half:
        model.half()

    @torch.no_grad()
    def predict(frame):
        frame = cv2.resize(frame, (1280, 720))
        img = letterbox(frame, 640)[0]
        img = np.ascontiguousarray(img[:, :, ::-1].transpose(2, 0, 1))  # BGR -> RGB, kanal önce
        img = torch.from_numpy(img).to(device)
        img = (img.half() if half else img.float()) / 255
        _, _, lanes = model(img.unsqueeze(0))
        mask = lane_line_mask(lanes).astype(np.uint8)
        return cv2.resize(mask, (SIZE, SIZE)), show_seg_result(frame, mask)

    return predict


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YOLOPv2 ile şerit takibi")
    parser.add_argument("--weights", default="yolopv2.pt", help="model dosyası (varsayılan: yolopv2.pt)")
    add_arguments(parser)
    args = parser.parse_args()
    run(args, load_predictor(args.weights), LANE_OFFSET)
