# Canon AT-1 cạnh máy Pentax (`lib3d/world/camera.js` `CANON`)

Mẫu: "Canon AT-1 Retro Camera" của AleixoAlonso (Sketchfab, CC BY 4.0), ống kính FD 50 mm f/1.4.

## Dựng `canon.glb`

`node make.mjs <source.glb> <out.glb> [size]`. Cần `@gltf-transform` 4.2, `meshoptimizer`, `sharp`. Trang dùng `size` 512 (3 MB còn 392 KB).

- Vật liệu đổi sang đục: mẫu để BLEND, nhưng ảnh chỉ trong suốt ở mép đảo UV (0,1 % điểm ảnh). Để BLEND thì máy tự sắp lớp sai.

## Trong trang

- Ô: ô của `bronzeHead` (`decor/build.js` `CELL_OF`), ngay cạnh ô máy Pentax.
- Mẫu tính bằng mét, ống kính theo +z. Khung máy (mm): gốc trên trục ống kính; x = x mẫu, y = y mẫu − 31,9, z = z mẫu + 14,3.
- Thân + ống kính là một lưới: `CANON.cut` cắt bằng shader thành 7 phần: 0 thân, 1 nắp trên, 2 nắp đáy, 3 mặt hộp gương, 4 lưng, 5 ống kính, 6 chụp mắt. 5 núm là node riêng.

| | mm (khung máy) |
|---|---|
| lưng (mặt ngoài) | z −4,8 |
| mặt trước thân / mặt ngàm | z 34,7 / 36,3 |
| ống kính | z > 36,3 và bán kính < 34,5 (biển tên Canon trên ngàm ở lại với nắp trên) |
| chụp mắt | z < −5,5 và y > 10 |
| đường nối nắp trên / nắp đáy | y 30,1 / −27,9 |
| đáy | y −31,9 |
| trục cần lên phim = núm tốc độ | x −56,9, z 13,4 |
| nút chụp | x −35, z 20,8 |
| núm tua (trên nút thử pin) | x 50,3, z 13,4 |

- Phần trong: `camparts.js` với `CANON.inner` (mặt ngàm, đường nối, trục núm). Kính cùng kiểu Gauss của máy Pentax, phóng to 0,7/0,55 cho vừa ống. Bỏ `gov` (máy này định giờ màn trập bằng điện).
- Đường nối nắp trên chọn theo hình, không đo được trên lưới.

## Tấm X-quang

Như máy Pentax (`../camera/README.md`), dùng `VCAN` và `CANON`:

1. `PLAYWRIGHT=… node ../camera/xray_dump.cjs URL meshes.json VCAN`
2. `python3 xray.py meshes.json`
3. `python3 ../camera/xray_put.py xray.json ../../lib3d/world/camxray.js CANON`

Bẫy: tên node bắt đầu bằng `#`, nên `xray.py` tách tên bằng `rsplit('#', 1)`.
