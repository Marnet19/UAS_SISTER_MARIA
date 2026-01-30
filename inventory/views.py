from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Plant, Supplier, CareInstruction, Transaksi
from .serializers import PlantSerializer, SupplierSerializer, CareInstructionSerializer, TransaksiSerializer

# --- 1. ViewSet Master Data (Tanaman) ---
class PlantViewSet(viewsets.ModelViewSet):
    queryset = Plant.objects.all()
    serializer_class = PlantSerializer
    
    # Syarat UAS: Publik boleh lihat (GET), tapi cuma Staff/Login yang boleh edit
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    # Syarat UAS: Fitur Search & Ordering
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['popular_name', 'scientific_name'] 
    ordering_fields = ['price', 'stock', 'popular_name']

class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class CareInstructionViewSet(viewsets.ModelViewSet):
    queryset = CareInstruction.objects.all()
    serializer_class = CareInstructionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

# --- 2. ViewSet Transaksi (Logika Utama) ---
class TransaksiViewSet(viewsets.ModelViewSet):
    queryset = Transaksi.objects.all()
    serializer_class = TransaksiSerializer
    # Hanya user login yang boleh transaksi
    permission_classes = [permissions.IsAuthenticated] 

    # LOGIKA: Override fungsi create (saat data dibuat)
    def create(self, request, *args, **kwargs):
        # 1. Ambil ID tanaman yang mau dibeli dari input user
        plant_id = request.data.get('plant')
        
        # 2. Cari tanamannya di database
        try:
            plant_obj = Plant.objects.get(id=plant_id)
        except Plant.DoesNotExist:
            return Response({'error': 'Tanaman tidak ditemukan'}, status=404)

        # 3. CEK STOK (Poin Kunci UAS)
        if plant_obj.stock < 1:
            return Response({'error': 'Maaf, stok tanaman ini habis!'}, status=400)

        # 4. Jika aman, kurangi stok -1
        plant_obj.stock -= 1
        plant_obj.save()

        # 5. Simpan data transaksi
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Otomatis set 'user' jadi orang yang sedang login
        serializer.save(user=request.user)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # LOGIKA: Custom Action "Kembalikan/Batalkan"
    # Diakses via POST: /api/transaksi/{id}/kembalikan/
    @action(detail=True, methods=['post'])
    def kembalikan(self, request, pk=None):
        transaksi = self.get_object()

        # Cek status dulu, jangan sampai dikembalikan 2x
        if transaksi.status == 'KEMBALI':
            return Response({'pesan': 'Transaksi ini sudah dikembalikan sebelumnya'}, status=400)

        # 1. Update status jadi KEMBALI
        transaksi.status = 'KEMBALI'
        transaksi.tanggal_kembali = timezone.now()
        transaksi.save()

        # 2. Kembalikan Stok Tanaman (+1)
        plant = transaksi.plant
        plant.stock += 1
        plant.save()

        return Response({'pesan': 'Berhasil dikembalikan, stok tanaman bertambah 1'})