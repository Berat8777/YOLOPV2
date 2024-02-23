import time
import cv2
import torch
import numpy as np
import time
from simple_pid import PID

time.sleep(1)
fps_start_time = 0
fps = 0

def calculate_angle(A, B, C):
    # Vektörleri oluştur
    AB = B - A
    AC = C - A

    # Vektörlerin normalizasyonu
    AB_normalized = AB / np.linalg.norm(AB)
    AC_normalized = AC / np.linalg.norm(AC)

    # İç çarpımı al
    dot_product = np.dot(AB_normalized, AC_normalized)

    # Arccos fonksiyonu ile açıyı hesapla
    angle_rad = np.arccos(dot_product)
    angle_deg = np.degrees(angle_rad)

    return angle_deg

def oranlayici(eski_aralik, yeni_aralik, deger):
    eski_min, eski_max = eski_aralik
    yeni_min, yeni_max = yeni_aralik
    
    # Eski aralıktaki değerin normalize edilmiş halini hesaplayın
    normalize_deger = (deger - eski_min) / (eski_max - eski_min)
    
    # Yeni aralıktaki değeri hesaplayın
    yeni_deger = yeni_min + (normalize_deger * (yeni_max - yeni_min))
    
    return yeni_deger


eski_aralik = (-90, 90)
yeni_aralik = (-1, 1)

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
    return img, (dw, dh,ratio)

def lane_line_mask(ll = None):
    ll_predict = ll[:, :, 12:372,:]
    ll_seg_mask = torch.nn.functional.interpolate(ll_predict, scale_factor=2, mode='bilinear')
    ll_seg_mask = torch.round(ll_seg_mask).squeeze(1)
    ll_seg_mask = ll_seg_mask.int().squeeze().cpu().numpy()
    return ll_seg_mask

def driving_area_mask(seg = None):
    da_predict = seg[:, :, 12:372,:]
    da_seg_mask = torch.nn.functional.interpolate(da_predict, scale_factor=2, mode='bilinear')
    _, da_seg_mask = torch.max(da_seg_mask, 1)
    da_seg_mask = da_seg_mask.int().squeeze().cpu().numpy()
    return da_seg_mask

def show_seg_result(img, result):
    
    color_area = np.zeros((result[0].shape[0], result[0].shape[1], 3), dtype=np.uint8)
    
    color_area[result[0] == 1] = [0, 255, 0]

    color_area[result[1] == 1] = [255, 0, 0]
    
    color_seg = color_area
    
    color_seg = color_seg[..., ::-1]
    
    color_mask = np.mean(color_seg, 2)
   
    img[color_mask != 0] = img[color_mask != 0] * 0.5 + color_seg[color_mask != 0] * 0.5
    img= cv2.resize(img,size)
    img= img.astype(np.uint8)
 
    return img

def detect():
    # setting and directories
    global source
    
    imgsz  = 640

    
    cap=cv2.VideoCapture(source)
                   
    while True: 
        global fps_start_time
        _, frame = cap.read()
        frame= cv2.resize(frame,(1280,720))
        basla = time.perf_counter()

        fps_end_time =time.time()
        time_diff = fps_end_time - fps_start_time
        fps = 1/(time_diff)
        fps_start_time = fps_end_time
        fps_text = "FPS: {:.2f}".format(fps)
        cv2.putText(frame, fps_text, (5,50), cv2.FONT_HERSHEY_COMPLEX, 2, (0,255,0), 2)
        img0 = frame
        img = letterbox(img0, imgsz)[0]

        # Convert
        img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, to 3x416x416
        img = np.ascontiguousarray(img)

        img = torch.from_numpy(img).to(device)
        img = img.half() if half else img.float()  # uint8 to fp16/32
        img /= 255.0  # 0 - 255 to 0.0 - 1.0

        if img.ndimension() == 3:
            img = img.unsqueeze(0)

        [pred,anchor_grid],seg,ll= model(img)
        
        ll_seg_mask = lane_line_mask(ll)
        
        #driving_area =driving_area_mask(seg)
        
        pred_image =show_seg_result(img0, (ll_seg_mask,ll_seg_mask))

        ll_seg_mask = ll_seg_mask.astype(np.uint8)

        mask_sol_karsi = ll_seg_mask.copy()
        mask_sag_karsi = ll_seg_mask.copy()
        
        def mask_of_sol(mask_sol_karsi):
            mask_sol_karsi=cv2.resize(mask_sol_karsi,(512,512))
            polygons = np.array([[(0, 290), (197, 290), (52, 290)],[(197,290),(0,290),(0,512)],[(197,512),(0,512),(197,290)]]) 
            mask = np.zeros_like(mask_sol_karsi) 
            cv2.fillPoly(mask, polygons, 1) 
            mask_sol_karsi = cv2.bitwise_and(mask_sol_karsi, mask)  
            return mask_sol_karsi
    
        def mask_of_sag(mask_sag_karsi):
            mask_sag_karsi=cv2.resize(mask_sag_karsi,(512,512))
            polygons = np.array([[(440,290),(512,290),(315,290)],[(315,290),(512,290),(512,512)],[(315,512),(512,512),(315,290)]]) 
            mask = np.zeros_like(mask_sag_karsi)  
            cv2.fillPoly(mask, polygons, 1)   #Biz resmi 255e böldük o yüzden 1 olmalı burası 
            mask_sag_karsi = cv2.bitwise_and(mask_sag_karsi, mask)  
            return mask_sag_karsi
        
        
        cv2.line(pred_image,(0,290), (52,290), (69,15,28), 3)      
        cv2.line(pred_image,(52,290),(197,290),(69,15,28), 3)
        cv2.line(pred_image,(197,290),(197,512),(69,15,28),3)
        
        cv2.line(pred_image,(315,290),(440,290),(69,15,28),3)
        cv2.line(pred_image,(512,290),(440,290),(69,15,28),3)
        cv2.line(pred_image,(315,290),(315,512),(69,15,28),3)

        solserit=mask_of_sol(mask_sol_karsi)
        sagserit=mask_of_sag(mask_sag_karsi)
        
        #-------------------------------------------------------------------------------------------------
        ret, solserit_thresh = cv2.threshold(solserit, 0.01, 1, cv2.THRESH_BINARY) #En doğru değer 0.0001de verdi  nesne sayısı olarak da 0.01 doğru değeri veriyor
        solserit_thresh = solserit_thresh.astype(np.uint8)

        ret, sagserit_thresh = cv2.threshold(sagserit, 0.01, 1, cv2.THRESH_BINARY) #En doğru değer 0.0001de verdi  nesne sayısı olarak da 0.01 doğru değeri veriyor
        sagserit_thresh = sagserit_thresh.astype(np.uint8)
        #-----------------------------------------------------------------------------------------------
        
        interested_value = 1  

        #Sol pikseller
        interested_pixels = np.where(solserit_thresh == interested_value)
        pixel_sol = len(interested_pixels[0])

        #Sağ piseller
        interested_pixels = np.where(sagserit_thresh == interested_value)
        pixel_sag = len(interested_pixels[0])

        #------------------------------------------------------------------------------------------------------

        M = cv2.moments(solserit)              
        N = cv2.moments(sagserit)             
                 
        
        if pixel_sol>800 and pixel_sag>800:
            cx1 = int(M['m10']/M['m00'])                 
            cy1 = int(M['m01']/M['m00'])                 
            cv2.circle(pred_image,(cx1,cy1),3,(255,255,255),-1) 
            cv2.putText(pred_image,"Sol M",(cx1,cy1),cv2.FONT_HERSHEY_COMPLEX,0.5,(255,255,255),1,cv2.LINE_8)     
        
            cx2 = int(N['m10']/N['m00'])                                      
            cy2 = int(N['m01']/N['m00'])                                       
            cv2.circle(pred_image,(cx2,cy2),3,(255,255,255),-1)                       
            cv2.putText(pred_image,"Sag M",(cx2,cy2),cv2.FONT_HERSHEY_COMPLEX,0.5,(255,255,255),1,cv2.LINE_8)  

        
            ax1= (cx1+cx2)//2                  
            ay1= (cy1+cy2)//2                              
            

        elif pixel_sol>800 :
            cx1 = int(M['m10']/M['m00'])                 
            cy1 = int(M['m01']/M['m00'])                 
            cv2.circle(pred_image,(cx1,cy1),3,(255,255,255),-1) 
            cv2.putText(pred_image,"Sol M",(cx1,cy1),cv2.FONT_HERSHEY_COMPLEX,0.5,(255,255,255),1,cv2.LINE_8) 

            ax1= cx1+120
            ay1= cy1
            

        elif pixel_sag>800:
            cx2 = int(N['m10']/N['m00'])                                      
            cy2 = int(N['m01']/N['m00'])                                       
            cv2.circle(pred_image,(cx2,cy2),3,(255,255,255),-1)                       
            cv2.putText(pred_image,"Sag M",(cx2,cy2),cv2.FONT_HERSHEY_COMPLEX,0.5,(255,255,255),1,cv2.LINE_8)  

            ax1= cx2-120
            ay1= cy2

        else:
            print("şerit yok")                                    

        #-------------------------------------------------------------------------------------------------
            
        try:
        
            A = np.array([256, 512]) 
            B = np.array([256, 420])  
            C = np.array([ax1, ay1])  

            angle = calculate_angle(A, B, C)
            cv2.line(pred_image, (ax1, 512), (ax1,400), (0, 255, 255), 3)   
            cv2.line(pred_image, (256, 512), (ax1,400), (0, 255,0), 3)  
            
            
            if ax1<256:
                angle=-(angle//1)
                cv2.putText(pred_image, f"{angle:.2f} derece", (ax1, 400), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 1, cv2.LINE_AA)
                
            
            else:
                
                angle= (angle//1)
                cv2.putText(pred_image, f"{angle:.2f} derece", (ax1, 400), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 1, cv2.LINE_AA)
                

            pid = PID(1.8, 1.5 ,4.5, setpoint=0)   #P=1.8      I=1.5        D=4.5    mükemmel simülasyon değerleri  
            pid.output_limits = (-15, 15) 
            
            output=int(pid(angle))

            if angle>8:
                output=output-6 
                print(f"Direksiyon Açısı>>>>>>{output}")
                steering_angle = oranlayici(eski_aralik, yeni_aralik, output)
                
            
            elif angle<-8:
                output=output+6  
                print(f"Direksiyon Açısı>>>>>>{output}")
                steering_angle = oranlayici(eski_aralik, yeni_aralik, output)

            else:
                output= output
                print(f"Direksiyon Açısı>>>>>>{output}")
                steering_angle = oranlayici(eski_aralik, yeni_aralik, output)

        except:
            print("şerit tespit edilemedi")


        # Print time (inference)
        bitir = time.perf_counter()
        zaman = bitir-basla
        cv2.imshow("a",pred_image)
        if cv2.waitKey(1) & 0xFF ==ord('q'):
            break

if __name__ == '__main__':
    
    # Load model

    source = 0
    
    weights= "/home/berat/Desktop/Modeller/yolopv2.pt"

    size = (512,512)

    model  = torch.jit.load(weights)
    device =  torch.device("cuda" if torch.cuda.is_available() else "cpu")
    half = device.type != 'cpu'  # half precision only supported on CUDA
    model = model.to(device)
    if half:
        model.half()  # to FP16  
    model.eval()
    
    with torch.no_grad():
            detect()
