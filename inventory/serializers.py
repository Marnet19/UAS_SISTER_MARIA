from rest_framework import serializers
from .models import Plant, Supplier, CareInstruction, Transaksi

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'

class CareInstructionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CareInstruction
        fields = '__all__'

class PlantSerializer(serializers.ModelSerializer):
    supplier_detail = SupplierSerializer(source='supplier', read_only=True)
    # TAMBAHKAN many=True di sini karena relasinya Many-to-Many
    care_detail = CareInstructionSerializer(source='care_instructions', read_only=True, many=True)

    class Meta:
        model = Plant
        fields = '__all__'

class TransaksiSerializer(serializers.ModelSerializer):
    nama_peminjam = serializers.ReadOnlyField(source='user.username')
    nama_tanaman = serializers.ReadOnlyField(source='plant.popular_name')

    class Meta:
        model = Transaksi
        fields = ['id', 'plant', 'user', 'nama_tanaman', 'nama_peminjam', 'tanggal_transaksi', 'tanggal_kembali', 'status']
        read_only_fields = ['user', 'tanggal_transaksi', 'tanggal_kembali']