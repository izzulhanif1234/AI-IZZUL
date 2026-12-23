import sys, numpy as np, cv2, onnxruntime as ort, os
S = ort.InferenceSession(sys.argv[1], providers=['CPUExecutionProvider']); H = os.path.dirname(os.path.abspath(__file__))
for f in sys.argv[2:]:
    im = cv2.imread(f'{H}/photo/{f}.jpg'); x = cv2.resize(im, (924, 518), interpolation=cv2.INTER_AREA)[:, :, ::-1]/255.; x = ((x-[.485, .456, .406])/[.229, .224, .225]).transpose(2, 0, 1)[None].astype('f4')
    d = S.run(None, {S.get_inputs()[0].name: x})[0].squeeze(); d = (d-d.min())/(d.max()-d.min()); d = cv2.resize(d.astype('f4'), (1920, 1080), interpolation=cv2.INTER_CUBIC)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype('f4')/255; g2 = cv2.GaussianBlur(g, (0, 0), .8); e = np.hypot(cv2.Sobel(g2, 5, 1, 0), cv2.Sobel(g2, 5, 0, 1)); dd = np.hypot(cv2.Sobel(d, 5, 1, 0), cv2.Sobel(d, 5, 0, 1)); e = np.clip(e*1.5+dd*3, 0, 1)
    cv2.imwrite(f'{H}/data/{f}.png', (np.dstack([g, e, np.clip(d, 0, 1)])*255).astype('u1')); print(f, 'ok')      # RGB = depth, edges, luma
