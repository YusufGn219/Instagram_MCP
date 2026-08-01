# instagram-mcp

Tek bir Instagram işletme hesabı için Instagram Graph API'yi (Instagram Login business akışı) saran MCP sunucusu: medya, paylaşım, yorumlar, istatistikler ve Direct Message.

## Kurulum

1. Bağımlılıkları kur:
   ```
   pip install -r requirements.txt
   ```
2. `.env.example` dosyasını `.env` olarak kopyala ve değerleri doldur:
   ```
   INSTAGRAM_TOKEN=              # long-lived erişim token'ı
   INSTAGRAM_USER_ID=            # Instagram-scoped kullanıcı ID'si (GET /me'den alınır)
   INSTAGRAM_APP_SECRET=         # Meta app'in Instagram App Secret'ı (Instagram ürünü > API setup with Instagram login)
   INSTAGRAM_TOKEN_EXPIRES_AT=   # Unix timestamp; ilk çalıştırmada boş bırak, sunucu yenileme sırasında dolduruyor
   ```
3. Sunucuyu çalıştır:
   ```
   python server.py
   ```
   MCP protokolünü stdio üzerinden konuşuyor — MCP client'ını (ör. Claude Code / Claude Desktop config) bu komuta yönlendir.

### MCP client'a bağlama

Claude Desktop / Claude Code MCP config dosyası için örnek girdi:

```json
{
  "mcpServers": {
    "instagram-mcp": {
      "command": "python",
      "args": ["C:/path/to/instagram-mcp/server.py"]
    }
  }
}
```

Sunucu `.env`'i kendisi başlangıçta yüklüyor (`server.py`), bu yüzden client config'e kimlik bilgisi eklemeye gerek yok.

### Tipik kullanım akışı

Normal bir oturum genelde şöyle gider:

1. `check_token` — herhangi bir şey yapmadan önce token'ın geçerli olduğunu teyit et.
2. `get_media` — bir `media_id` bulmak için son gönderileri listele, ya da yeni içerik paylaşmak için `publish_photo` / `publish_video` / `publish_story_photo`.
3. `get_comments` / `reply_to_comment` / `add_comment` — bir gönderideki yorumları yönet ya da etkileşime gir.
4. `get_account_insights` / `get_media_insights` / `get_follower_demographics` — analitik verileri çek.
5. `get_conversations` → `get_messages` → `send_message` — DM'leri oku ve yanıtla (sadece hesaba daha önce mesaj atmış kullanıcılara).

Normal kullanımda `refresh_token`'ı elle çağırmana gerek yok — yukarıdaki her tool çağrısı, token'ın süresi 10 günden azsa önce onu opportunistic olarak yeniliyor (aşağıdaki "Token yaşam döngüsü"ne bak).

### İlk token'ı alma

Meta App Dashboard'da, app'in **Instagram > API setup with Instagram login** sayfasında:
1. Hedef Instagram hesabına **Instagram Tester** rolünü ata (App roles > Roles) ve daveti Instagram hesabının ayarlarından kabul et.
2. "1. Generate access tokens" altında, hesabın yanındaki **Generate token**'a tıkla.
3. O token'ı `INSTAGRAM_TOKEN`'a, orada gösterilen hesap ID'sini de `INSTAGRAM_USER_ID`'ye koy.
4. `INSTAGRAM_TOKEN_EXPIRES_AT`'i doldurmak için `refresh_token` tool'unu bir kere çağır (ya da `auth.ensure_token_fresh()`'i çalıştır).

## Token yaşam döngüsü

- Bu akıştan gelen token'lar long-lived (~60 gün) ama kalıcı değil.
- `server.py`, her tool çağrısından önce opportunistic olarak `auth.ensure_token_fresh()`'i çağırıyor ve süre 10 günden az kaldığında otomatik yenileyip yeni token'ı `.env`'e geri yazıyor.
- Bu sadece sunucu gerçekten çağrıldığında tetikleniyor. Sunucu ~60 günlük pencere boyunca hiç kullanılmazsa token yine de süresi dolabilir — bu durumda yukarıdaki "İlk token'ı alma" adımlarını tekrarla.
- `check_token` mevcut durumu raporlar; `refresh_token` yenilemeyi zorlar.

## Tool'lar

| Tool | Açıklama |
|---|---|
| `check_token` | Mevcut token'ın geçerliliğini / kalan gün sayısını raporlar |
| `refresh_token` | Süresi 10 günden azsa token'ı zorla yeniler |
| `get_media` | Son medya gönderilerini listeler |
| `get_media_detail` | Belirli bir medya gönderisinin detaylarını getirir |
| `publish_photo` | Feed'e fotoğraf paylaşır |
| `publish_video` | Feed'e video/Reel paylaşır |
| `publish_story_photo` | Fotoğrafı Story olarak paylaşır |
| `get_comments` | Bir medya gönderisindeki yorumları listeler |
| `reply_to_comment` | Bir yoruma yanıt verir |
| `hide_comment` | Bir yorumu gizler/gösterir |
| `delete_comment` | Bir yorumu siler |
| `add_comment` | Bir medya gönderisine yorum ekler |
| `get_account_insights` | Hesap düzeyinde istatistikler (impressions, reach, vb.) |
| `get_media_insights` | Belirli bir medya gönderisinin istatistikleri |
| `get_follower_demographics` | Takipçi dağılımı (yaş/şehir/ülke/cinsiyet) |
| `get_conversations` | DM konuşma thread'lerini listeler |
| `get_messages` | Bir DM thread'indeki mesajları listeler |
| `send_message` | DM gönderir (sadece hesaba daha önce mesaj atmış kullanıcılara — Instagram soğuk mesaja izin vermiyor) |

## Test

```
pip install -r requirements-dev.txt
pytest
```

Test suite tüm Instagram API çağrılarını (`respx` ile) mock'luyor ve sahte kimlik bilgileri kullanıyor — gerçek `.env`'ine ya da canlı API'ye hiç dokunmuyor. Kapsadıkları:
- `auth.py` — süre hesaplama, yenilemenin ne zaman atlandığı/tetiklendiği, başarısız bir yenilemenin sessizce yutulmak yerine hata fırlatması.
- `graph.py` — istek kurulumu (auth parametresi, JSON gövde) ve hata yönetimi.
- `tools/*.py` — her tool'un istek şekli ve yanıt işleme mantığı, fotoğraf/video/story paylaşıp-bekleme akışı dahil.
- `server.py` — tool dispatch'i, ve çağrı öncesi token kontrolünün başarısız olsa bile diğer tool'ları engellemediği.

## Notlar

- Gerekli izinler: `instagram_business_basic`, `instagram_business_manage_messages`, `instagram_business_content_publish`, `instagram_business_manage_insights`, `instagram_business_manage_comments`.
- `.env` canlı bir erişim token'ı içeriyor — asla commit etme. `.gitignore` zaten hariç tutuyor.
