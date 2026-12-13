from clinic import content


def clinic_info(request):
    return {
        'clinic': content.get_clinic(),
        'contacts': content.get_contacts(),
    }
